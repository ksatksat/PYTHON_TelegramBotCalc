import os
import logging
import ast
from telegram import Update
from telegram.ext import (ApplicationBuilder, 
    CommandHandler, ContextTypes, MessageHandler, filters)

#Confugure logging
t_logging = logging.getLogger(__name__)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

#Safe evaluator using AST
def safe_eval(expr: str) -> float:
    '''
    Safely evaluate a basic arithmetic expression containing numbers and +,-,*,/,**,//,% operators.
    '''
    # parse expression into AST
    node = ast.parse(expr, mode='eval')
    #define allowed nodes
    # ast.Num - it is depricated and replased by ast.Constant
    allowed_nodes = {
        ast.Expression, ast.BinOp, ast.UnaryOp, ast.Num, ast.Constant,
        ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow,
        ast.FloorDiv, ast.Mod, ast.UAdd, ast.USub,
    }
    for subnode in ast.walk(node):
        if type(subnode) not in allowed_nodes:
            raise ValueError(f"Unsupported expression: {expr}")
    return eval(compile(node, '<string>', 'eval'))
# /calc command handler
async def calc_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    '''
    Handle /calc command. Usage: /calc 2+3*5
    '''
    if context.args:
        expr = ' '.join(context.args)
        try:
            result = safe_eval(expr)
            await update.message.reply_text(f"Result: {result}")
        except Exception as e:
            await update.message.reply_text(f"Error: {str(e)}")
    else:
        await update.message.reply_text("Usage: /calc <expression>\nExample: /calc 2 + 3 * (4 - 1)")
#Fallback handler: parse plain messages starting with calc
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text.strip()
    if text.lower().startswith('calc '):
        expr = text[5:]
        try:
            result = safe_eval(expr)
            await update.message.reply_text(f"Result: {result}")
        except Exception as e:
            await update.message.reply_text(f"Error: {str(e)}")
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a welcome message when the command /start is issued."""
    await update.message.reply_text(
        "Welcome to Calculator Bot!\nUse /calc <expression> to calculate.\n"\
        "For example: /calc 12 / (2 + 4)"
    )
if __name__ == '__main__':
    '''2. Hard-code it into your script (less secure)
    If you don’t want to fiddle with environment 
    variables, you can replace the os.getenv 
    call with a literal string in'''
    #Read token from environment variable
    #TOKEN = os.getenv('BOT_TOKEN')
    TOKEN = "7562870481:AAH6WBzDR4NbznS6DRMuZCY0dtas6R84kAk"
    if not TOKEN:
        t_logging.error('BOT_TOKEN environment variable not set')
        exit(1)
    #Build application
    app = ApplicationBuilder().token(TOKEN).build()
    #Register handlers
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('calc', calc_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    #Start the bot
    t_logging.info('Starting Calculator Bot...')
    app.run_polling()