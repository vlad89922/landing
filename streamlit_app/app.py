import os
import logging
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

try:
    from streamlit.runtime.scriptrunner import get_script_run_ctx
except ModuleNotFoundError:  # pragma: no cover
    get_script_run_ctx = None  # type: ignore[assignment]

try:
    from streamlit.runtime.runtime import Runtime
except ModuleNotFoundError:  # pragma: no cover
    Runtime = None  # type: ignore[assignment]

from streamlit.logger import get_logger

st.set_page_config(
    page_title="IT Landing Studio",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ASSETS_ROOT = Path(
    os.environ.get(
        "STREAMLIT_ASSETS_DIR",
        str(Path(__file__).resolve().parent / "assets" / "images"),
    )
).expanduser().resolve()

TELEGRAM_CTA_URL = "https://t.me/podslusheno_prk"
LOGGER = get_logger("landing.cta")
LOGGER.setLevel(logging.INFO)


def _get_client_context() -> dict[str, str]:
    """Extract request metadata (IP, user agent) for the active Streamlit session."""
    if get_script_run_ctx is None:
        return {}

    ctx = get_script_run_ctx()
    if ctx is None:
        return {}

    runtime = None
    if Runtime is not None:
        try:
            runtime = Runtime.instance()
        except RuntimeError:
            runtime = None

    if runtime is None:
        return {}

    session_mgr = getattr(runtime, "_session_mgr", None)
    if session_mgr is None:
        return {}

    try:
        session_info = session_mgr.get_active_session_info(ctx.session_id)
    except Exception:
        session_info = None

    if session_info is None:
        return {}

    client = getattr(session_info, "client", None)
    request = getattr(client, "request", None)
    if request is None:
        return {}

    headers = getattr(request, "headers", {}) or {}
    forwarded_for = ""
    user_agent = ""
    if hasattr(headers, "get"):
        forwarded_for = headers.get("X-Forwarded-For", "") or headers.get("x-forwarded-for", "")
        user_agent = headers.get("User-Agent", "") or headers.get("user-agent", "")

    remote_ip = getattr(request, "remote_ip", "") or ""
    client_ip = forwarded_for.split(",")[0].strip() if forwarded_for else remote_ip

    return {"ip": client_ip or "unknown", "user_agent": user_agent or "unknown"}


def _parse_user_agent(user_agent: str) -> tuple[str, str]:
    """Approximate device category and browser name from a user agent string."""
    ua = user_agent.lower()

    browser_signatures = [
        ("edg", "Microsoft Edge"),
        ("chrome", "Chrome"),
        ("firefox", "Firefox"),
        ("safari", "Safari"),
        ("opera", "Opera"),
        ("opr", "Opera"),
        ("msie", "Internet Explorer"),
        ("trident", "Internet Explorer"),
    ]

    browser = "Unknown"
    for signature, name in browser_signatures:
        if signature in ua:
            browser = name
            break

    device = "Desktop"
    if any(keyword in ua for keyword in ("ipad", "tablet")):
        device = "Tablet"
    elif any(keyword in ua for keyword in ("iphone", "android", "mobile")):
        device = "Mobile"

    return device, browser


def _log_cta_click() -> None:
    """Log CTA click with best-effort client metadata."""
    context = _get_client_context()
    user_agent = context.get("user_agent", "unknown")
    device, browser = _parse_user_agent(user_agent)

    LOGGER.info(
        "CTA clicked -> device=%s browser=%s ip=%s user_agent=%s",
        device,
        browser,
        context.get("ip", "unknown"),
        user_agent,
    )


def _open_external_link(url: str) -> None:
    """Trigger opening an external URL in a new browser tab."""
    components.html(
        f"""
        <script>
        const targetUrl = "{url}";
        const newTab = window.top?.open(targetUrl, "_blank", "noopener,noreferrer");
        if (newTab === null) {{
            window.top.location.href = targetUrl;
        }}
        </script>
        """,
        height=0,
    )


def _show_image(image_name: str, caption: str | None = None, use_full_width: bool = True) -> None:
    """Render image when available, otherwise show a reminder to add it."""
    image_path = ASSETS_ROOT / image_name
    if image_path.exists():
        image_width = "stretch" if use_full_width else "content"
        st.image(str(image_path), caption=caption, width=image_width)
    else:
        st.info(
            f"Загрузите файл `{image_name}` в `{ASSETS_ROOT}` "
            f"для отображения {caption or 'изображения'}."
        )


def render_hero_section() -> None:
    with st.container():
        col_text, col_media = st.columns([3, 2], gap="large")

        with col_text:
            st.markdown("### Лендинги под IT-проекты")
            st.title("Лендинги для IT-проектов, которыми пользуются")
            st.write(
                "Делаем мощные страницы для SaaS, Ai-стартапов и технологичных сервисов — "
                "от идеи до релиза за 3 дня."
            )
            if st.button("Запустить проект", type="primary"):
                _log_cta_click()
                _open_external_link(TELEGRAM_CTA_URL)

        with col_media:
            _show_image(
                "hero-team-monitor.png",
                caption="",
            )


def render_why_us_section() -> None:
    st.divider()
    st.subheader("Почему мы")
    st.markdown("## IT-лендинг под ваш стек и задачи")

    bullet_points = [
        "Учитываем специфику B2B/B2C и AI-продуктов.",
        "Учитываем мобильную и десктоп аудиторию.",
        "Встраиваем подборки, демо-видео и интеграции.",
        "Все решения — на базе данных и автоматизации.",
        "Опыт с AI-проектами в портфолиою.",
    ]
    st.markdown("\n".join(f"- {item}" for item in bullet_points))

    with st.expander("Инфографика компетенций", expanded=True):
        _show_image(
            "why-it-landing.png",
            caption="Интеграции • UX • Техническая оптимизация • Аналитика",
        )


def render_process_section() -> None:
    st.divider()
    st.subheader("Как мы работаем")
    st.markdown("## Модульный процесс — привычный для разработчиков")

    steps = [
        "Получаем вводные о вашем сервисе или продукте.",
        "Согласовываем структуру: скетчи, wireframes, user journey.",
        "Пишем тексты, делаем прототип в вашей Figma, Notion или Git.",
        "Верстаем, запускаем, подключаем метрики (GA, Метрика, GTM).",
        "Отдаем репозиторий и инструкции для командного использования.",
    ]

    for index, step in enumerate(steps, start=1):
        st.markdown(f"**{index}. {step}**")

    _show_image(
        "process-pipeline.png",
        caption="",
    )


def render_portfolio_section() -> None:
    st.divider()
    st.subheader("Наши работы")
    st.markdown("## Запускаем IT-стартапы и сервисы")
    st.write(
        "В портфолио — лендинги для SaaS, AI-сервисов, fintech-продуктов и сервисов для dev-команд."
    )

    portfolio_items = [
        ("portfolio-saas.png", "SaaS-платформа", "Чистый интерфейс с карточками и CTA «Start Free Trial»."),
        ("portfolio-fintech.png", "Fintech-инструмент", "Акцент на безопасности и интеграции с банками."),
        ("portfolio-ai-bot.png", "AI-бот", "Анимация чекбоксов и диаграммы для демонстрации возможностей."),
        ("portfolio-dev-service.png", "Сервис для разработчиков", "Темная тема, консоль и выдача API key."),
    ]

    col_left, col_right = st.columns(2, gap="large")
    for column, items in ((col_left, portfolio_items[:2]), (col_right, portfolio_items[2:])):
        with column:
            for file_name, title, description in items:
                st.markdown(f"**{title}**")
                st.caption(description)
                _show_image(file_name, caption=title)


def render_testimonials_section() -> None:
    st.divider()
    st.subheader("Отзывы клиентов")
    st.markdown("## Фидбек от ИТ-команд")

    testimonials = [
        (
            "testimonial-cto.png",
            "CTO технологического стартапа",
            "«Работали по agile, внедрили все интеграции — структурно лучше западных аналогов. Спасибо!»",
        ),
        (
            "testimonial-founder.png",
            "Основатель SaaS-платформы",
            "«Запуск MVP с вашей посадочной дал рост регистрации на 34% за месяц.»",
        ),
        (
            "testimonial-product-manager.png",
            "Продукт-менеджер AI-сервиса",
            "«Четко учли наш стэк и процесс, команда легко продолжила работу по гайду.»",
        ),
    ]

    cols = st.columns(len(testimonials), gap="large")
    for column, (image, role, quote) in zip(cols, testimonials):
        with column:
            _show_image(image, caption=role, use_full_width=False)
            st.caption(quote)


def render_pricing_section() -> None:
    st.divider()
    st.subheader("Тарифы и заказ")
    st.markdown("## Для MVP, пилота или масштабирования")

    pricing_tiers = [
        ("MVP-пакет", "Базовый лендинг + интеграция с CRM", "от 29 000 ₽"),
        ("Growth", "Лендинг + блог, формы и A/B тесты", "от 49 000 ₽"),
        ("Enterprise", "Любые интеграции и документация для разработчиков", "от 89 000 ₽"),
    ]

    cols = st.columns(len(pricing_tiers), gap="large")
    for column, (title, description, price) in zip(cols, pricing_tiers):
        with column:
            st.markdown(f"### {title}")
            st.write(description)
            st.markdown(f"**{price}**")

    st.button("Оставить заявку", key="pricing_cta", type="primary")

    _show_image(
        "pricing-diagram.png",
        caption="Рост метрик и архитектура лендинга для разных тарифов.",
    )


def render_contacts_section() -> None:
    st.divider()
    st.subheader("Контакты")
    st.markdown("## Быстрая консультация")

    col_form, col_visual = st.columns([3, 2], gap="large")
    with col_form:
        with st.form("contact_form"):
            name = st.text_input("Имя")
            email = st.text_input("Рабочий e-mail")
            project_link = st.text_input("Ссылка на проект или репозиторий")
            task_description = st.text_area("Опишите задачу", height=150)
            submitted = st.form_submit_button("Отправить")
            if submitted:
                st.success(
                    "Спасибо! Мы свяжемся с вами в течение рабочего дня и согласуем следующий шаг."
                )

    with col_visual:
        _show_image(
            "contact-lab.png",
            caption="Технологичная лаборатория с логотипами ключевых стеков: React, Python, AWS и др.",
        )


def main() -> None:
    render_hero_section()
    render_why_us_section()
    render_process_section()
    render_portfolio_section()
    render_testimonials_section()
    render_pricing_section()
    render_contacts_section()


if __name__ == "__main__":
    main()
