from app.agents.router_agent import run_router_agent
from app.agents.hr_agent import run_hr_agent
from app.agents.finance_agent import run_finance_agent
from app.agents.security_agent import run_security_agent
from app.agents.support_agent import run_support_agent

from app.services.conversation_service import ConversationService

from app.utils.logger import logger


class ChatbotService:

    @staticmethod
    def process_message(
        db,
        user_id: int,
        message: str,
        conversation_id: int | None = None,
    ):
        try:
            logger.info(f"User {user_id} sent message: {message}")

            # Create new conversation if not provided
            if conversation_id is None:
                conversation = ConversationService.create_conversation(
                    db=db,
                    user_id=user_id,
                    title=message[:50] or "New Conversation",
                )

                conversation_id = conversation.id

                logger.info(
                    f"Created new conversation {conversation_id} for user {user_id}"
                )

            else:
                conversation = ConversationService.get_conversation(
                    db,
                    conversation_id
                )

                if not conversation:
                    logger.error(
                        f"Conversation {conversation_id} not found"
                    )
                    raise Exception("Conversation not found")

                if conversation.user_id != user_id:
                    logger.warning(
                        f"User {user_id} attempted access to conversation {conversation_id}"
                    )
                    raise Exception("Unauthorized conversation access")

            # Save current user message
            ConversationService.save_message(
                db,
                conversation_id,
                "user",
                message
            )

            logger.info(
                f"User message saved in conversation {conversation_id}"
            )

            # Get recent chat history
            history = ConversationService.get_recent_messages(
                db=db,
                conversation_id=conversation_id,
                limit=10
            )

            # Convert DB messages to LLM format
            chat_history = [
                {
                    "role": msg.role,
                    "content": msg.content
                }
                for msg in history[:-1]  # Exclude current message
            ]

            logger.info(
                f"Loaded {len(chat_history)} historical messages"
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
                    chat_history=chat_history
                )

            elif "[FINANCE]" in detected_tag:
                logger.info("Routing to Finance Agent")
                response = run_finance_agent(
                    user_query=message,
                    chat_history=chat_history
                )

            elif "[HR_POLICY]" in detected_tag:
                logger.info("Routing to HR Agent")
                response = run_hr_agent(
                    user_query=message,
                    chat_history=chat_history
                )

            else:
                logger.info("Routing to Support Agent")
                response = run_support_agent(
                    user_query=message,
                    chat_history=chat_history
                )

            # Save assistant response
            ConversationService.save_message(
                db,
                conversation_id,
                "assistant",
                response
            )

            logger.info(
                f"Assistant response saved in conversation {conversation_id}"
            )

            logger.info(
                f"Conversation {conversation_id} processed successfully"
            )

            return {
                "conversation_id": conversation_id,
                "detected_tag": detected_tag,
                "response": response
            }

        except Exception as e:
            logger.error(
                f"ChatbotService Error: {str(e)}",
                exc_info=True
            )
            raise