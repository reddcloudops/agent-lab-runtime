import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from .chat_service import chat_service
from .logger import logger
from .config import settings


class TelegramBot:
    """Telegram bot adapter for Jarvis."""
    
    def __init__(self):
        self.token = settings.telegram_bot_token
        self.app = None
        logger.info("Telegram bot initialized")
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        user = update.effective_user
        logger.info(f"Telegram /start from {user.username or user.id}")
        
        welcome_message = f"""Hello! I'm {settings.agent_name}, your personal AI assistant.

I can help you with:
• Planning and architecture decisions
• System coordination
• Tracking decisions and next actions

Just send me a message and I'll respond!"""
        
        await update.message.reply_text(welcome_message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        help_text = f"""**{settings.agent_name} Commands**

/start - Start conversation
/help - Show this help message

Just send me any message and I'll respond!"""
        
        await update.message.reply_text(help_text)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle incoming text messages."""
        user = update.effective_user
        message_text = update.message.text
        
        user_id = f"telegram_{user.username or user.id}"
        logger.info(f"Telegram message from {user_id}: {message_text[:50]}...")
        
        try:
            # Send typing indicator
            await update.message.chat.send_action("typing")
            
            # Process message through Jarvis chat service
            response = await chat_service.process_message(message_text, user_id=user_id)
            
            # Send response
            await update.message.reply_text(response)
            
        except Exception as e:
            logger.error(f"Telegram message handling error: {e}")
            await update.message.reply_text(
                "I encountered an error processing your message. Please try again."
            )
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors."""
        logger.error(f"Telegram error: {context.error}")
    
    def run(self):
        """Run the Telegram bot."""
        logger.info("Starting Telegram bot...")
        
        # Create application
        self.app = Application.builder().token(self.token).build()
        
        # Add handlers
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("help", self.help_command))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.app.add_error_handler(self.error_handler)
        
        # Start polling
        logger.info("Telegram bot polling started")
        self.app.run_polling(allowed_updates=Update.ALL_TYPES)


def main():
    """Entry point for Telegram bot."""
    if not settings.telegram_enabled:
        logger.info("Telegram bot disabled in config")
        return
    
    if not settings.telegram_bot_token:
        logger.error("TELEGRAM_BOT_TOKEN not set")
        return
    
    bot = TelegramBot()
    bot.run()


if __name__ == "__main__":
    main()
