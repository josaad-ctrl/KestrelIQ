"""Contract-compliant API; lifespan finishes index setup before serving traffic."""

import asyncio
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.assistant import GroundedAssistant
from app.config import Settings, get_settings
from app.llm import GenerationError, GenerationTimeout
from app.schemas import AskRequest, AskResponse
from app.service import build_service


class RequestDeadline:
    """Bound parsing, retrieval and generation for each HTTP request."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        started = False

        async def tracked_send(message):
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            async with asyncio.timeout(scope["app"].state.request_timeout):
                await self.app(scope, receive, tracked_send)
        except TimeoutError:
            if started:
                raise
            await JSONResponse({"error": "Request timed out"}, status_code=500)(scope, receive, send)


def create_app(service_factory: Callable[[Settings], GroundedAssistant] = build_service,
               settings: Settings | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI):
        config = settings if settings is not None else get_settings()
        application.state.request_timeout = config.request_timeout
        try:
            service = await asyncio.to_thread(service_factory, config)
        except Exception:
            raise RuntimeError("Policy service initialization failed; check configuration, policies and model cache") from None
        application.state.service = service

        base_url = f"http://{config.host}:{config.port}"

        print("\n" + "=" * 65)
        print("                       KESTRELIQ")
        print("             Intelligence grounded in evidence.")
        print("=" * 65)

        print("\nApplication initialized\n")
        print(f"Server:        {base_url}")
        print(f"Swagger UI:    {base_url}/docs")
        print(f"ReDoc:         {base_url}/redoc")
        print(f"Health Check:  {base_url}/health")
        print(f"OpenAPI JSON:  {base_url}/openapi.json")
        print(f"Ask Endpoint:  {base_url}/ask (POST)")

        print("\n" + "=" * 65 + "\n", flush=True)

        try:
            yield
        finally:
            await service.aclose()
            application.state.service = None

    application = FastAPI(title="KestrelIQ", lifespan=lifespan)
    application.state.service = None
    application.state.request_timeout = 45
    application.add_middleware(RequestDeadline)

    @application.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError):
        return JSONResponse({"error": "Provide question as a nonblank string of 1–1000 characters"}, status_code=422)

    @application.exception_handler(GenerationError)
    async def generation_failure(request: Request, exc: GenerationError):
        message = "Request timed out" if isinstance(exc, GenerationTimeout) else "Policy service failed"
        return JSONResponse({"error": message}, status_code=500)

    @application.exception_handler(HTTPException)
    async def http_failure(request: Request, exc: HTTPException):
        message = "Not found" if exc.status_code == 404 else "Request could not be processed"
        if exc.status_code == 503:
            message = "Service not ready"
        return JSONResponse({"error": message}, status_code=exc.status_code, headers=exc.headers)

    @application.exception_handler(Exception)
    async def internal_failure(request: Request, exc: Exception):
        return JSONResponse({"error": "Internal service failure"}, status_code=500)

    @application.get("/health")
    async def health():
        if application.state.service is None:
            raise HTTPException(status_code=503)
        return {"status": "ok"}

    @application.post("/ask", response_model=AskResponse)
    async def ask(body: AskRequest):
        if application.state.service is None:
            raise HTTPException(status_code=503)
        return await application.state.service.ask(body.question)

    return application


app = create_app()


def main() -> None:
    import uvicorn

    settings = get_settings()
    uvicorn.run(app, host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
