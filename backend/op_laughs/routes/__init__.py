import fastapi

from op_laughs.routes import catalog, core

api_router = fastapi.APIRouter()
api_router.include_router(core.router)
api_router.include_router(catalog.router)
