import fastapi
from .user_routes import router as user_router
from .conversation_routes import router as conversation_router
from .chatbot_routes import router as chat_router
from .auth_routes import router as auth_router

router = fastapi.APIRouter()
router.include_router(user_router, prefix="/users", tags=["users"])
router.include_router(conversation_router, prefix="/conversations", tags=["conversations"])
router.include_router(chat_router, prefix="/chat", tags=["chat"])
router.include_router(auth_router, prefix="/auth", tags=["auth"])