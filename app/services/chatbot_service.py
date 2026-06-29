from app.agents.router_agent import run_router_agent
from app.agents.hr_agent import run_hr_agent
from app.agents.finance_agent import run_finance_agent
from app.agents.security_agent import run_security_agent
from app.agents.support_agent import run_support_agent

from app.services.conversation_service import ConversationService
from app.config.config import settings
from app.utils.logger import logger
from app.utils.summarizer import summarize_history, generate_title


class ChatbotService:

    @staticmethod
    def process_message(
        db,
        user_id: str,
        message: str,
        session_id: str | None = None,
    ):
        try:
            logger.info(f"User {user_id} sent message: {message}")

            # Create new conversation if not provided
            if session_id is None:
                title = generate_title(message)
                conversation = ConversationService.create_conversation(
                    db=db,
                    user_id=user_id,
                    title=title,
                )

                session_id = conversation.id

                logger.info(
                    f"Created new conversation {session_id} for user {user_id}"
                )

            else:
                conversation = ConversationService.get_conversation(
                    db,
                    session_id
                )

                if not conversation:
                    logger.error(
                        f"Conversation {session_id} not found"
                    )
                    raise Exception("Conversation not found")

                if conversation.user_id != user_id:
                    logger.warning(
                        f"User {user_id} attempted access to conversation {session_id}"
                    )
                    raise Exception("Unauthorized conversation access")

            # Save current user message
            ConversationService.save_message(
                db,
                session_id,
                "user",
                message
            )

            logger.info(
                f"User message saved in conversation {session_id}"
            )

            # Get recent chat history
            history = ConversationService.get_recent_messages(
                db=db,
                session_id=session_id,
                limit=10
            )

            # Convert DB messages to LLM format
            chat_history = [
                {
                    "role": msg.role,
                    "content": msg.content
                }
                for msg in history[-settings.LAST_N_MESSAGES:]  
            ]

            context_summary = summarize_history(chat_history)

            logger.info(
                f"Generated context summary: '{context_summary}'"
            )

            # Route query
            detected_tag = run_router_agent(message)

            logger.info(
                f"Router classified query as: {detected_tag}"
            )

            # Dispatch to appropriate agent
            if "[SECURITY_ALERT]" in detected_tag:
                logger.info("Routing to Security Agent")
                response = run_security_agent(
                    user_query=message,
                    context_summary=context_summary
                )

            elif "[FINANCE]" in detected_tag:
                logger.info("Routing to Finance Agent")
                response = run_finance_agent(
                    user_query=message,
                    context_summary=context_summary
                )

            elif "[HR_POLICY]" in detected_tag:
                logger.info("Routing to HR Agent")
                response = run_hr_agent(
                    user_query=message,
                    context_summary=context_summary
                )

            else:
                logger.info("Routing to Support Agent")
                response = run_support_agent(
                    user_query=message,
                    context_summary=context_summary
                )

            # Save assistant response
            ConversationService.save_message(
                db,
                session_id,
                "assistant",
                response
            )

            logger.info(
                f"Assistant response saved in conversation {session_id}"
            )

            logger.info(
                f"Conversation {session_id} processed successfully"
            )

            return {
                "session_id": session_id,
                "detected_tag": detected_tag,
                "response": response
            }

        except Exception as e:
            logger.error(
                f"ChatbotService Error: {str(e)}",
                exc_info=True
            )
            raise