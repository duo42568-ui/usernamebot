from src.interfaces.formatter import IMessageFormatter
from src.models.query import LookupResult, QueryType


class PersianMessageFormatter(IMessageFormatter):
    """
    Formats messages in clear, user-friendly Persian language.
    Adheres to the IMessageFormatter interface (SRP & LSP).
    """

    def format_lookup_result(self, result: LookupResult) -> str:
        """Format the lookup result into a readable Persian response."""
        if not result.success:
            err = result.error_message or "موردی با این مشخصات یافت نشد."
            return (
                f"❌ {err}\n\n"
                "💡 نکته: لطفاً از صحت شناسه عددی یا نام کاربری وارد شده اطمینان حاصل فرمایید."
            )

        chat = result.chat
        if chat is None:
            return "❌ اطلاعاتی یافت نشد."

        lines = []

        if result.query.query_type == QueryType.ID:
            lines.append("🔍 نتیجه جستجو با شناسه عددی:")
            lines.append(f"🆔 شناسه (ID): `{chat.id}`")

            if chat.username:
                lines.append(f"👤 نام کاربری (Username): @{chat.username}")
            else:
                lines.append("⚠️ نام کاربری: این حساب نام کاربری (Username) ندارد.")

        else:  # QueryType.USERNAME
            lines.append("🔍 نتیجه جستجو با نام کاربری:")
            if chat.username:
                lines.append(f"👤 نام کاربری (Username): @{chat.username}")
            else:
                lines.append(f"👤 نام کاربری استعلام شده: {result.query.target_value}")

            lines.append(f"🆔 شناسه عددی (ID): `{chat.id}`")

        # Additional chat details if available
        if chat.full_name:
            lines.append(f"🏷 نام: {chat.full_name}")

        lines.append(f"📌 نوع حساب: {chat.display_type}")

        if chat.bio:
            lines.append(f"📝 بیو: {chat.bio}")
        elif chat.description:
            lines.append(f"📝 توضیحات: {chat.description}")

        return "\n".join(lines)

    def format_start_message(self) -> str:
        """Format friendly welcome message."""
        return (
            "👋 سلام! به بازوی یابنده شناسه و نام کاربری بله خوش آمدید.\n\n"
            "کافی است یکی از موارد زیر را ارسال کنید:\n"
            "1️⃣ **شناسه عددی (ID):** برای دریافت نام کاربری (مثال: `12345678`)\n"
            "2️⃣ **نام کاربری (Username):** برای دریافت شناسه عددی (مثال: `username` یا `username@`)\n\n"
            "⚡️ همچنین از اعداد فارسی نیز پشتیبانی می‌شود."
        )

    def format_help_message(self) -> str:
        """Format help explanation."""
        return (
            "📖 راهنمای استفاده از ربات:\n\n"
            "🔹 **تبدیل شناسه به نام کاربری:**\n"
            "شناسه عددی فرد، کانال یا گروه را ارسال کنید تا نام کاربری و مشخصات آن نمایش داده شود.\n\n"
            "🔹 **تبدیل نام کاربری به شناسه:**\n"
            "نام کاربری مورد نظر را با علامت @ یا بدون آن ارسال کنید تا شناسه عددی یکتای آن را دریافت نمایید.\n\n"
            "دستورات:\n"
            "/start - شروع کار با بازو\n"
            "/help - نمایش راهنما"
        )

    def format_invalid_input(self) -> str:
        """Format validation failure message."""
        return (
            "⚠️ ورودی ارسال شده نامعتبر است!\n\n"
            "لطفاً یکی از دو حالت زیر را ارسال کنید:\n"
            "• شناسه عددی (مثال: `12345678`)\n"
            "• نام کاربری معتبر (مثال: `username` یا `username@`)"
        )
