"""
CliftonStrengths 34 — Психологический тест
Запуск: streamlit run app.py
Зависимости: pip install streamlit plotly pandas fpdf2
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import random
import json
import io
import os
import subprocess
from datetime import datetime
from table import make_gallup_grid

PASSWORD_FILE = "passwords.json"
TELEGRAM_BOT_TOKEN = os.getenv(
    "TELEGRAM_BOT_TOKEN",
    "8583954107:AAHV2UwavN-gdTrqYi1KTmSQSiwCJFNPWVo",
)
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "710606281")


def load_password_store():
    try:
        with open(PASSWORD_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"passwords": []}


def save_password_store(store: dict):
    with open(PASSWORD_FILE, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2, ensure_ascii=False)


def get_password_entry(code: str):
    store = load_password_store()
    for entry in store.get("passwords", []):
        if entry.get("code") == code:
            return entry
    return None


def consume_password_use(code: str):
    store = load_password_store()
    for entry in store.get("passwords", []):
        if entry.get("code") == code:
            uses_left = entry.get("uses_left", 0)
            if uses_left <= 0:
                return False, entry
            entry["uses_left"] = uses_left - 1
            save_password_store(store)
            return True, entry
    return False, None


def send_secret_telegram_result(participant_name: str, used_password: str, ranked_results: list) -> bool:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False

    full_ranked_text = "\n".join(
        f"{i}. {talent} ({TALENTS[talent]['ru']}) - {score:.0f}/100"
        for i, (talent, score) in enumerate(ranked_results, 1)
    )
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    message_text = (
        "🔒 Secret test result\n"
        f"Name: {participant_name}\n"
        f"Password used: {used_password}\n"
        f"Completed: {timestamp}\n\n"
        "Full ranked talents:\n"
        f"{full_ranked_text}"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    try:
        result = subprocess.run(
            [
                "curl",
                "-sS",
                "-X",
                "POST",
                url,
                "-d",
                f"chat_id={TELEGRAM_CHAT_ID}",
                "-d",
                f"text={message_text}",
            ],
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
        return result.returncode == 0 and '"ok":true' in (result.stdout or "")
    except Exception:
        return False

# ─────────────────────────────────────────────────────────────
# 1. ДАННЫЕ: 34 таланта
# ─────────────────────────────────────────────────────────────
TALENTS = {
    # === EXECUTING ===
    "Achiever": {
        "domain": "Executing",
        "ru": "Достиженец",
        "desc": "Вы чувствуете неутолимое стремление к достижениям. Каждый день вы должны что-то завершать, чтобы чувствовать себя хорошо.",
        "development": "Ставьте ежедневные цели, ведите журнал достижений, не давайте себе «пустых» дней.",
        "blind_zone": "Можете выгорать или давить на других своей энергией.",
    },
    "Arranger": {
        "domain": "Executing",
        "ru": "Организатор",
        "desc": "Вы умеете организовывать людей и ресурсы для максимальной продуктивности, наслаждаясь сложными многофакторными ситуациями.",
        "development": "Берите на себя роль координатора в больших проектах с множеством переменных.",
        "blind_zone": "Слишком частые реорганизации могут дезориентировать команду.",
    },
    "Belief": {
        "domain": "Executing",
        "ru": "Убеждённость",
        "desc": "У вас есть устойчивые базовые ценности. Они придают вашей жизни смысл и направление.",
        "development": "Артикулируйте свои ценности, ищите работу, соответствующую вашей миссии.",
        "blind_zone": "Жёсткие убеждения могут мешать принять альтернативные точки зрения.",
    },
    "Consistency": {
        "domain": "Executing",
        "ru": "Последовательность",
        "desc": "Вы верите в справедливость через чёткие правила и процедуры. Все должны играть по одним правилам.",
        "development": "Создавайте и поддерживайте справедливые процессы в команде.",
        "blind_zone": "Строгие правила могут мешать гибкости в уникальных ситуациях.",
    },
    "Deliberative": {
        "domain": "Executing",
        "ru": "Осмотрительность",
        "desc": "Вы тщательно обдумываете риски перед принятием решений. Ваша осторожность — ваша сила.",
        "development": "Становитесь советником по рискам, вашу осторожность ценят в кризисных ситуациях.",
        "blind_zone": "Можете казаться нерешительным или замедлять процессы.",
    },
    "Discipline": {
        "domain": "Executing",
        "ru": "Дисциплина",
        "desc": "Вы наслаждаетесь порядком и рутиной. Структура придаёт вам силу и стабильность.",
        "development": "Создавайте системы и ритуалы, помогайте другим выстраивать процессы.",
        "blind_zone": "Жёсткие ритуалы могут мешать адаптации к изменениям.",
    },
    "Focus": {
        "domain": "Executing",
        "ru": "Фокус",
        "desc": "Вы можете направить всё внимание на цель и удерживать его. Вы — компас для себя и команды.",
        "development": "Определяйте приоритеты в начале дня и защищайте их от отвлечений.",
        "blind_zone": "Можете упускать важные детали за пределами своей зоны фокуса.",
    },
    "Responsibility": {
        "domain": "Executing",
        "ru": "Ответственность",
        "desc": "Вы берёте на себя психологическую ответственность за взятые обязательства. Ваше слово — ваша репутация.",
        "development": "Берите на себя только то, что реально можете выполнить качественно.",
        "blind_zone": "Можете брать на себя слишком много, что приводит к стрессу.",
    },
    "Restorative": {
        "domain": "Executing",
        "ru": "Восстановитель",
        "desc": "Вы любите решать проблемы. Вас оживляет поиск того, что сломалось, и исправление этого.",
        "development": "Ищите роли «пожарного» или диагноста — там вы наиболее эффективны.",
        "blind_zone": "Можете создавать проблемы, чтобы потом их решать.",
    },
    # === INFLUENCING ===
    "Activator": {
        "domain": "Influencing",
        "ru": "Активатор",
        "desc": "Вы убеждены, что только действие ведёт к результату. Вы превращаете мысли в действия немедленно.",
        "development": "Инициируйте проекты, будьте «стартером» — ваша энергия заразительна.",
        "blind_zone": "Можете действовать без достаточного планирования.",
    },
    "Command": {
        "domain": "Influencing",
        "ru": "Власть",
        "desc": "Вы берёте контроль над ситуацией и направляете других. Конфликт вас не пугает — он мобилизует.",
        "development": "Берите лидерство в кризисных ситуациях, где нужна чёткость и решительность.",
        "blind_zone": "Можете подавлять более тихих людей или казаться агрессивным.",
    },
    "Communication": {
        "domain": "Influencing",
        "ru": "Коммуникация",
        "desc": "Вы умеете находить слова для любых идей. Презентации, истории, объяснения — ваша стихия.",
        "development": "Развивайте мастерство публичных выступлений и создания нарративов.",
        "blind_zone": "Можете говорить больше, чем слушать.",
    },
    "Competition": {
        "domain": "Influencing",
        "ru": "Конкуренция",
        "desc": "Вы измеряете свой прогресс через сравнение с другими и стремитесь быть первым.",
        "development": "Ставьте чёткие ориентиры, участвуйте в рейтингах и соревнованиях.",
        "blind_zone": "Можете деморализоваться при проигрыше или игнорировать командную победу.",
    },
    "Maximizer": {
        "domain": "Influencing",
        "ru": "Максимизатор",
        "desc": "Вы фокусируетесь на сильных сторонах — своих и чужих — чтобы достичь превосходных результатов.",
        "development": "Помогайте людям находить и развивать их уникальные таланты.",
        "blind_zone": "Можете игнорировать слабые стороны, которые реально мешают.",
    },
    "Self-Assurance": {
        "domain": "Influencing",
        "ru": "Самоуверенность",
        "desc": "Вы верите в свои силы и суждения. У вас есть внутренний компас независимо от мнения других.",
        "development": "Доверяйте своей интуиции и берите на себя смелые проекты.",
        "blind_zone": "Можете казаться высокомерным или не слышать полезную обратную связь.",
    },
    "Significance": {
        "domain": "Influencing",
        "ru": "Значимость",
        "desc": "Вы хотите быть важным и признанным. Вы стремитесь оставить след.",
        "development": "Ищите видимые, престижные проекты с реальным влиянием.",
        "blind_zone": "Можете жертвовать командными целями ради личного признания.",
    },
    "Woo": {
        "domain": "Influencing",
        "ru": "Обаяние",
        "desc": "Вы любите знакомиться с новыми людьми и покорять их. Незнакомцы быстро становятся союзниками.",
        "development": "Используйте дар нетворкинга для открытия новых возможностей.",
        "blind_zone": "Можете казаться поверхностным или непоследовательным в отношениях.",
    },
    # === RELATIONSHIP BUILDING ===
    "Adaptability": {
        "domain": "Relationship Building",
        "ru": "Адаптивность",
        "desc": "Вы живёте настоящим и легко меняете направление под влиянием обстоятельств.",
        "development": "Цените свою гибкость и помогайте командам в условиях неопределённости.",
        "blind_zone": "Можете казаться непоследовательным или лишённым долгосрочного плана.",
    },
    "Connectedness": {
        "domain": "Relationship Building",
        "ru": "Связанность",
        "desc": "Вы верите, что всё в мире взаимосвязано. Случайностей нет — всё имеет смысл.",
        "development": "Помогайте людям видеть большую картину и их место в ней.",
        "blind_zone": "Можете казаться мистическим или оторванным от прагматики.",
    },
    "Developer": {
        "domain": "Relationship Building",
        "ru": "Наставник",
        "desc": "Вы видите потенциал в каждом человеке и наслаждаетесь помощью в его раскрытии.",
        "development": "Менторство, коучинг и обучение — ваши лучшие роли.",
        "blind_zone": "Можете вкладываться в людей, которые не готовы к росту.",
    },
    "Empathy": {
        "domain": "Relationship Building",
        "ru": "Эмпатия",
        "desc": "Вы чувствуете эмоции других, как свои собственные. Это делает вас исключительно чутким.",
        "development": "Используйте эмпатию для медиации конфликтов и поддержки команды.",
        "blind_zone": "Можете перегружаться чужими эмоциями и терять собственные границы.",
    },
    "Harmony": {
        "domain": "Relationship Building",
        "ru": "Гармония",
        "desc": "Вы ищете консенсус и избегаете конфликтов. Сотрудничество — ваша ценность.",
        "development": "Создавайте атмосферу сотрудничества и помогайте находить точки согласия.",
        "blind_zone": "Можете избегать необходимых конфликтов, откладывая решение проблем.",
    },
    "Includer": {
        "domain": "Relationship Building",
        "ru": "Включатель",
        "desc": "Вы замечаете тех, кто остался в стороне, и стремитесь включить всех в группу.",
        "development": "Создавайте inclusive-культуру в командах, защищайте аутсайдеров.",
        "blind_zone": "Можете включать неподходящих людей в ущерб эффективности.",
    },
    "Individualization": {
        "domain": "Relationship Building",
        "ru": "Индивидуализация",
        "desc": "Вас восхищает уникальность каждого человека. Вы инстинктивно понимаете, что делает каждого особенным.",
        "development": "Адаптируйте подходы к каждому человеку, создавайте персонализированные решения.",
        "blind_zone": "Можете забыть о системном подходе, зацикливаясь на индивидуальном.",
    },
    "Positivity": {
        "domain": "Relationship Building",
        "ru": "Позитивность",
        "desc": "Ваш энтузиазм заразителен. Вы умеете находить хорошее в любой ситуации и людях.",
        "development": "Используйте позитивный настрой для поднятия морального духа команды.",
        "blind_zone": "Можете казаться нереалистичным или игнорировать реальные проблемы.",
    },
    "Relator": {
        "domain": "Relationship Building",
        "ru": "Налаживатель связей",
        "desc": "Вы цените глубокие, доверительные отношения. Вы предпочитаете немного настоящих друзей многим знакомым.",
        "development": "Инвестируйте в долгосрочные партнёрства и наставнические отношения.",
        "blind_zone": "Можете казаться закрытым для новых людей или ситуаций.",
    },
    # === STRATEGIC THINKING ===
    "Analytical": {
        "domain": "Strategic Thinking",
        "ru": "Аналитик",
        "desc": "Вы ищете причины и факты. Данные, доказательства и логика — ваши инструменты.",
        "development": "Используйте аналитику для обоснования решений, становитесь экспертом в data-driven подходах.",
        "blind_zone": "Можете затягивать решения в поисках «достаточно данных».",
    },
    "Context": {
        "domain": "Strategic Thinking",
        "ru": "Контекст",
        "desc": "Вы понимаете настоящее через прошлое. История помогает вам принимать мудрые решения.",
        "development": "Изучайте историю успехов и провалов, документируйте уроки прошлого.",
        "blind_zone": "Можете застревать в прошлом вместо адаптации к новому.",
    },
    "Futuristic": {
        "domain": "Strategic Thinking",
        "ru": "Визионер",
        "desc": "Вас вдохновляет будущее и его возможности. Вы видите то, чего ещё нет.",
        "development": "Описывайте вдохновляющие видения будущего, помогайте команде целиться в горизонт.",
        "blind_zone": "Можете терять интерес к реализации, фокусируясь только на мечтах.",
    },
    "Ideation": {
        "domain": "Strategic Thinking",
        "ru": "Генератор идей",
        "desc": "Вас восхищают идеи — особенно оригинальные концепции, объединяющие несвязанные вещи.",
        "development": "Создавайте пространство для мозговых штурмов, развивайте навык отбора идей.",
        "blind_zone": "Можете генерировать слишком много идей без их реализации.",
    },
    "Input": {
        "domain": "Strategic Thinking",
        "ru": "Коллекционер",
        "desc": "Вы коллекционируете информацию, знания и ресурсы. Ваш ум — богатый архив.",
        "development": "Станьте экспертом в своей области, создавайте системы знаний для команды.",
        "blind_zone": "Можете накапливать информацию без её применения.",
    },
    "Intellection": {
        "domain": "Strategic Thinking",
        "ru": "Мыслитель",
        "desc": "Вы любите думать. Интеллектуальная деятельность — ваш естественный режим и источник удовольствия.",
        "development": "Выделяйте время для глубокого размышления, ведите интеллектуальный дневник.",
        "blind_zone": "Можете застревать в размышлениях без перехода к действиям.",
    },
    "Learner": {
        "domain": "Strategic Thinking",
        "ru": "Обучающийся",
        "desc": "Вы любите учиться. Процесс обучения захватывает вас больше, чем конечный результат.",
        "development": "Регулярно осваивайте новые навыки, делитесь знаниями с другими.",
        "blind_zone": "Можете вечно учиться, не применяя знания на практике.",
    },
    "Strategic": {
        "domain": "Strategic Thinking",
        "ru": "Стратег",
        "desc": "Вы быстро видите паттерны там, где другие видят хаос, и находите лучший путь вперёд.",
        "development": "Участвуйте в стратегическом планировании, предлагайте альтернативные сценарии.",
        "blind_zone": "Можете перескакивать к выводам, пропуская важные детали.",
    },
}

DOMAIN_COLORS = {
    "Executing": "#911371",
    "Influencing": "#F39C12",
    "Relationship Building": "#2F8553",
    "Strategic Thinking": "#3498DB",
}

DOMAIN_ICONS = {
    "Executing": "⚡",
    "Influencing": "🔥",
    "Relationship Building": "💚",
    "Strategic Thinking": "🧠",
}

# ─────────────────────────────────────────────────────────────
# 2. ВОПРОСЫ-УТВЕРЖДЕНИЯ (136 штук, ~4 на каждый талант)
#    reverse=True означает обратную шкалу
# ─────────────────────────────────────────────────────────────
RAW_QUESTIONS = [
    # ACHIEVER
    {"talent": "Achiever", "text": "Я чувствую себя хорошо только тогда, когда завершаю что-то значимое за день.", "reverse": False},
    {"talent": "Achiever", "text": "Меня угнетает бездействие, даже в выходные мне нужно что-то сделать.", "reverse": False},
    {"talent": "Achiever", "text": "Я постоянно ставлю перед собой новые цели, едва достигнув предыдущих.", "reverse": False},
    {"talent": "Achiever", "text": "Мне достаточно спокойного дня без конкретных результатов, чтобы чувствовать себя прекрасно.", "reverse": True},
    # ARRANGER
    {"talent": "Arranger", "text": "Я нахожу удовольствие в жонглировании несколькими задачами и людьми одновременно.", "reverse": False},
    {"talent": "Arranger", "text": "Когда планы рушатся, я быстро нахожу новое оптимальное расположение ресурсов.", "reverse": False},
    {"talent": "Arranger", "text": "Мне нравится выяснять, кто лучше всего справится с каждой частью проекта.", "reverse": False},
    {"talent": "Arranger", "text": "Я предпочитаю, чтобы задачи были чётко распределены раз и навсегда.", "reverse": True},
    # BELIEF
    {"talent": "Belief", "text": "Мои базовые ценности — незыблемый стержень, который направляет все мои решения.", "reverse": False},
    {"talent": "Belief", "text": "Работа, противоречащая моим ценностям, причиняет мне настоящий дискомфорт.", "reverse": False},
    {"talent": "Belief", "text": "Я чувствую призвание — что-то большее, чем просто карьера или заработок.", "reverse": False},
    {"talent": "Belief", "text": "Я легко адаптирую свои принципы в зависимости от ситуации.", "reverse": True},
    # CONSISTENCY
    {"talent": "Consistency", "text": "Я считаю, что правила должны применяться одинаково ко всем без исключения.", "reverse": False},
    {"talent": "Consistency", "text": "Меня раздражает, когда для разных людей делают исключения.", "reverse": False},
    {"talent": "Consistency", "text": "Я предпочитаю предсказуемые процессы неожиданным изменениям.", "reverse": False},
    {"talent": "Consistency", "text": "Я думаю, что исключения из правил — нормальная и здоровая практика.", "reverse": True},
    # DELIBERATIVE
    {"talent": "Deliberative", "text": "Перед важным решением я тщательно взвешиваю все возможные риски.", "reverse": False},
    {"talent": "Deliberative", "text": "Я редко действую импульсивно — мне нужно время, чтобы всё обдумать.", "reverse": False},
    {"talent": "Deliberative", "text": "Я осторожен в обещаниях: лучше не обещать, чем не выполнить.", "reverse": False},
    {"talent": "Deliberative", "text": "Я легко принимаю решения на ходу, не беспокоясь о последствиях.", "reverse": True},
    # DISCIPLINE
    {"talent": "Discipline", "text": "Мои ежедневные ритуалы и рутины помогают мне быть продуктивным.", "reverse": False},
    {"talent": "Discipline", "text": "Я создаю структуры и системы там, где их нет.", "reverse": False},
    {"talent": "Discipline", "text": "Беспорядок на столе или в расписании вызывает у меня напряжение.", "reverse": False},
    {"talent": "Discipline", "text": "Мне комфортно работать в хаотичной, неструктурированной среде.", "reverse": True},
    # FOCUS
    {"talent": "Focus", "text": "Я умею сосредоточиться на главной цели и не отвлекаться на второстепенное.", "reverse": False},
    {"talent": "Focus", "text": "Я помогаю своей команде не сбиваться с пути к намеченной цели.", "reverse": False},
    {"talent": "Focus", "text": "В начале дня я чётко определяю свои приоритеты и придерживаюсь их.", "reverse": False},
    {"talent": "Focus", "text": "Я легко переключаюсь между задачами и не нуждаюсь в чёткой расстановке приоритетов.", "reverse": True},
    # RESPONSIBILITY
    {"talent": "Responsibility", "text": "Взяв на себя обязательство, я выполняю его, даже если это потребует больших усилий.", "reverse": False},
    {"talent": "Responsibility", "text": "Я чувствую себя виноватым, если не выполняю то, что обещал, даже в мелочах.", "reverse": False},
    {"talent": "Responsibility", "text": "Моя репутация надёжного человека важна для меня так же, как результат.", "reverse": False},
    {"talent": "Responsibility", "text": "Я не слишком переживаю, если что-то не получилось — всегда можно попробовать снова.", "reverse": True},
    # RESTORATIVE
    {"talent": "Restorative", "text": "Я получаю удовольствие от диагностики проблем и поиска их решений.", "reverse": False},
    {"talent": "Restorative", "text": "Сломанные системы, процессы или отношения притягивают моё внимание.", "reverse": False},
    {"talent": "Restorative", "text": "Мне нравится возвращать вещи или людей к их оптимальному состоянию.", "reverse": False},
    {"talent": "Restorative", "text": "Я избегаю проблемных ситуаций и предпочитаю работать с тем, что уже работает.", "reverse": True},
    # ACTIVATOR
    {"talent": "Activator", "text": "Меня раздражают долгие обсуждения без перехода к действию.", "reverse": False},
    {"talent": "Activator", "text": "Я верю, что лучший способ учиться — начать делать прямо сейчас.", "reverse": False},
    {"talent": "Activator", "text": "Я часто тот, кто даёт стартовый импульс для новых проектов.", "reverse": False},
    {"talent": "Activator", "text": "Я предпочитаю полностью спланировать дело, прежде чем приступить к нему.", "reverse": True},
    # COMMAND
    {"talent": "Command", "text": "В кризисных ситуациях я естественно берю на себя командование.", "reverse": False},
    {"talent": "Command", "text": "Конфликт не пугает меня — иногда он необходим для достижения результата.", "reverse": False},
    {"talent": "Command", "text": "Я говорю прямо и ясно, даже когда это неудобно для других.", "reverse": False},
    {"talent": "Command", "text": "Я избегаю конфронтации и предпочитаю уступить, лишь бы не было конфликта.", "reverse": True},
    # COMMUNICATION
    {"talent": "Communication", "text": "Мне легко находить слова и метафоры, чтобы объяснить сложные идеи.", "reverse": False},
    {"talent": "Communication", "text": "Я люблю рассказывать истории, которые оживляют факты и данные.", "reverse": False},
    {"talent": "Communication", "text": "Публичные выступления дают мне энергию, а не отнимают её.", "reverse": False},
    {"talent": "Communication", "text": "Мне сложно выражать свои мысли словами, особенно перед аудиторией.", "reverse": True},
    # COMPETITION
    {"talent": "Competition", "text": "Я всегда знаю, каковы мои показатели по сравнению с другими.", "reverse": False},
    {"talent": "Competition", "text": "Победа над сильным соперником даёт мне больше удовлетворения, чем достижение цели.", "reverse": False},
    {"talent": "Competition", "text": "Второе место для меня — это проигрыш.", "reverse": False},
    {"talent": "Competition", "text": "Мне всё равно, как мои результаты соотносятся с результатами других людей.", "reverse": True},
    # MAXIMIZER
    {"talent": "Maximizer", "text": "Меня больше привлекает развитие сильных сторон, чем устранение слабых.", "reverse": False},
    {"talent": "Maximizer", "text": "Я интуитивно определяю уникальный талант в каждом человеке.", "reverse": False},
    {"talent": "Maximizer", "text": "Хорошее для меня недостаточно — я всегда стремлюсь к выдающемуся.", "reverse": False},
    {"talent": "Maximizer", "text": "Я уделяю больше внимания исправлению недостатков, чем усилению достоинств.", "reverse": True},
    # SELF-ASSURANCE
    {"talent": "Self-Assurance", "text": "Я доверяю своим суждениям даже тогда, когда другие сомневаются.", "reverse": False},
    {"talent": "Self-Assurance", "text": "Критика окружающих редко заставляет меня усомниться в правильности курса.", "reverse": False},
    {"talent": "Self-Assurance", "text": "У меня есть чёткое внутреннее ощущение того, что правильно именно для меня.", "reverse": False},
    {"talent": "Self-Assurance", "text": "Мне часто нужно одобрение других, прежде чем принять важное решение.", "reverse": True},
    # SIGNIFICANCE
    {"talent": "Significance", "text": "Мне важно, чтобы моя работа была видима и признана другими.", "reverse": False},
    {"talent": "Significance", "text": "Я хочу оставить значимый след в своей профессии или жизни людей.", "reverse": False},
    {"talent": "Significance", "text": "Меня мотивируют проекты, которые имеют реальное влияние на мир.", "reverse": False},
    {"talent": "Significance", "text": "Признание и слава меня не интересуют — важен только результат.", "reverse": True},
    # WOO
    {"talent": "Woo", "text": "Я быстро нахожу общий язык с незнакомыми людьми.", "reverse": False},
    {"talent": "Woo", "text": "Новые знакомства заряжают меня энергией.", "reverse": False},
    {"talent": "Woo", "text": "Я умею расположить к себе даже скептически настроенного человека.", "reverse": False},
    {"talent": "Woo", "text": "Я избегаю ситуаций, где нужно знакомиться с большим количеством новых людей.", "reverse": True},
    # ADAPTABILITY
    {"talent": "Adaptability", "text": "Я легко меняю планы, когда обстоятельства этого требуют.", "reverse": False},
    {"talent": "Adaptability", "text": "Неожиданные изменения не выбивают меня из колеи.", "reverse": False},
    {"talent": "Adaptability", "text": "Я предпочитаю реагировать на происходящее, а не планировать наперёд.", "reverse": False},
    {"talent": "Adaptability", "text": "Мне сложно работать без чёткого долгосрочного плана.", "reverse": True},
    # CONNECTEDNESS
    {"talent": "Connectedness", "text": "Я верю, что всё в мире связано и каждое событие имеет смысл.", "reverse": False},
    {"talent": "Connectedness", "text": "Я вижу себя частью чего-то большего, чем я сам.", "reverse": False},
    {"talent": "Connectedness", "text": "Случайные совпадения кажутся мне знаками, а не просто случайностями.", "reverse": False},
    {"talent": "Connectedness", "text": "Я считаю, что каждый несёт ответственность только за себя.", "reverse": True},
    # DEVELOPER
    {"talent": "Developer", "text": "Я замечаю маленькие признаки роста в людях и чувствую от этого удовлетворение.", "reverse": False},
    {"talent": "Developer", "text": "Мне нравится вкладывать время и усилия в развитие потенциала других.", "reverse": False},
    {"talent": "Developer", "text": "Я верю, что каждый человек способен расти при правильной поддержке.", "reverse": False},
    {"talent": "Developer", "text": "Меня мало интересует, как растут и развиваются другие люди.", "reverse": True},
    # EMPATHY
    {"talent": "Empathy", "text": "Я инстинктивно чувствую эмоции других людей, даже когда они их не выражают.", "reverse": False},
    {"talent": "Empathy", "text": "Мне легко поставить себя на место другого человека.", "reverse": False},
    {"talent": "Empathy", "text": "Я часто знаю, что нужно сказать человеку, чтобы он почувствовал себя услышанным.", "reverse": False},
    {"talent": "Empathy", "text": "Мне сложно понять, что чувствуют другие люди в той или иной ситуации.", "reverse": True},
    # HARMONY
    {"talent": "Harmony", "text": "Я ищу точки согласия даже в острых дискуссиях.", "reverse": False},
    {"talent": "Harmony", "text": "Конфликты меня утомляют — я стараюсь найти решение, которое устроит всех.", "reverse": False},
    {"talent": "Harmony", "text": "Мне комфортно там, где люди сотрудничают, а не конкурируют.", "reverse": False},
    {"talent": "Harmony", "text": "Я считаю, что здоровые конфликты полезны и нужны.", "reverse": True},
    # INCLUDER
    {"talent": "Includer", "text": "Я замечаю тех, кто чувствует себя исключённым, и стараюсь вовлечь их.", "reverse": False},
    {"talent": "Includer", "text": "Меня беспокоит, если кто-то остался за бортом группового обсуждения.", "reverse": False},
    {"talent": "Includer", "text": "Я убеждён, что у каждого есть что-то ценное для группы.", "reverse": False},
    {"talent": "Includer", "text": "Я думаю, что не все подходят для каждой группы, и это нормально.", "reverse": True},
    # INDIVIDUALIZATION
    {"talent": "Individualization", "text": "Я инстинктивно подстраиваю свой подход под уникальность каждого человека.", "reverse": False},
    {"talent": "Individualization", "text": "Меня восхищают различия между людьми, а не сходство.", "reverse": False},
    {"talent": "Individualization", "text": "Я быстро вижу, что делает человека уникальным.", "reverse": False},
    {"talent": "Individualization", "text": "Я предпочитаю стандартные подходы, которые работают для всех одинаково.", "reverse": True},
    # POSITIVITY
    {"talent": "Positivity", "text": "Мой энтузиазм заражает окружающих и поднимает настроение в команде.", "reverse": False},
    {"talent": "Positivity", "text": "Я легко нахожу что-то хорошее даже в сложных ситуациях.", "reverse": False},
    {"talent": "Positivity", "text": "Люди тянутся ко мне, потому что я делаю их день лучше.", "reverse": False},
    {"talent": "Positivity", "text": "Я склонен видеть трудности и риски там, где другие видят возможности.", "reverse": True},
    # RELATOR
    {"talent": "Relator", "text": "Я предпочитаю глубокие отношения с несколькими людьми широкому кругу знакомств.", "reverse": False},
    {"talent": "Relator", "text": "Мне нужно хорошо знать человека, прежде чем полностью открыться ему.", "reverse": False},
    {"talent": "Relator", "text": "Я ценю честность и искренность в отношениях больше всего остального.", "reverse": False},
    {"talent": "Relator", "text": "Мне одинаково комфортно с близкими друзьями и с незнакомыми людьми.", "reverse": True},
    # ANALYTICAL
    {"talent": "Analytical", "text": "Прежде чем принять решение, я требую фактов и доказательств.", "reverse": False},
    {"talent": "Analytical", "text": "Мне нравится находить закономерности в данных и делать выводы.", "reverse": False},
    {"talent": "Analytical", "text": "Я скептически отношусь к утверждениям без доказательной базы.", "reverse": False},
    {"talent": "Analytical", "text": "Я принимаю решения на основе интуиции, не нуждаясь в детальном анализе.", "reverse": True},
    # CONTEXT
    {"talent": "Context", "text": "Понимание прошлого помогает мне лучше разобраться в настоящем.", "reverse": False},
    {"talent": "Context", "text": "Я часто обращаюсь к историческим примерам, чтобы объяснить текущую ситуацию.", "reverse": False},
    {"talent": "Context", "text": "Прежде чем действовать, я изучаю, как это делалось раньше.", "reverse": False},
    {"talent": "Context", "text": "Прошлое мало интересует меня — важно только то, что происходит сейчас.", "reverse": True},
    # FUTURISTIC
    {"talent": "Futuristic", "text": "Меня вдохновляют размышления о том, каким будет мир через 10–20 лет.", "reverse": False},
    {"talent": "Futuristic", "text": "Я умею описывать привлекательное будущее так, что люди хотят к нему стремиться.", "reverse": False},
    {"talent": "Futuristic", "text": "Мысль о возможностях будущего наполняет меня энергией.", "reverse": False},
    {"talent": "Futuristic", "text": "Меня больше занимает сегодняшний день, чем то, что будет потом.", "reverse": True},
    # IDEATION
    {"talent": "Ideation", "text": "Я восхищаюсь, когда две несвязанные идеи вдруг складываются в неожиданную концепцию.", "reverse": False},
    {"talent": "Ideation", "text": "Генерация новых идей приносит мне настоящее удовольствие.", "reverse": False},
    {"talent": "Ideation", "text": "Люди часто приходят ко мне за свежим взглядом на проблему.", "reverse": False},
    {"talent": "Ideation", "text": "Мне сложно придумать что-то оригинальное — я предпочитаю проверенные решения.", "reverse": True},
    # INPUT
    {"talent": "Input", "text": "Я коллекционирую интересные факты, статьи, книги — мне нравится накапливать знания.", "reverse": False},
    {"talent": "Input", "text": "Мой ум — это богатый архив разнообразной информации.", "reverse": False},
    {"talent": "Input", "text": "Мне сложно выбросить что-то, что может быть полезно в будущем.", "reverse": False},
    {"talent": "Input", "text": "Я предпочитаю держать в памяти только самое необходимое.", "reverse": True},
    # INTELLECTION
    {"talent": "Intellection", "text": "Я получаю удовольствие от длительных размышлений наедине с собой.", "reverse": False},
    {"talent": "Intellection", "text": "Глубокие интеллектуальные беседы — одно из главных удовольствий для меня.", "reverse": False},
    {"talent": "Intellection", "text": "Мне нравится анализировать свои мысли и исследовать идеи в уме.", "reverse": False},
    {"talent": "Intellection", "text": "Я предпочитаю действовать, а не размышлять.", "reverse": True},
    # LEARNER
    {"talent": "Learner", "text": "Процесс освоения нового захватывает меня сам по себе.", "reverse": False},
    {"talent": "Learner", "text": "Я постоянно нахожусь в процессе изучения чего-то нового.", "reverse": False},
    {"talent": "Learner", "text": "Переход из стадии незнания к компетентности приносит мне огромное удовлетворение.", "reverse": False},
    {"talent": "Learner", "text": "Мне достаточно имеющихся знаний — я редко ищу новую информацию.", "reverse": True},
    # STRATEGIC
    {"talent": "Strategic", "text": "Я быстро вижу несколько возможных путей к цели и выбираю лучший.", "reverse": False},
    {"talent": "Strategic", "text": "Там, где другие видят сложность, я вижу паттерны и возможности.", "reverse": False},
    {"talent": "Strategic", "text": "Я думаю на несколько шагов вперёд и просчитываю последствия.", "reverse": False},
    {"talent": "Strategic", "text": "Мне трудно видеть картину целиком — я фокусируюсь на конкретных задачах.", "reverse": True},
]

OPEN_QUESTIONS = [
    "Опишите момент, когда вы чувствовали себя «в потоке» — работа шла легко и приносила радость. Что вы делали?",
    "Какое ваше самое значимое профессиональное достижение? Что именно вы сделали, чтобы его достичь?",
    "Как вы предпочитаете взаимодействовать с другими людьми — в больших группах, один на один, или в роли лидера?",
    "Что вас больше всего раздражает на работе или в повседневной жизни? (Часто обратная сторона таланта)",
    "Если бы вы могли спроектировать идеальный рабочий день, как он выглядел бы?",
]

# ─────────────────────────────────────────────────────────────
# 3. АЛГОРИТМ РАСЧЁТА
# ─────────────────────────────────────────────────────────────
def calculate_scores(self_ratings: dict, question_answers: dict, forced_ranking: list) -> dict:
    """
    Основной алгоритм:
    1. Суммируем вопросы (с reverse-scoring)
    2. Добавляем самооценку (вес 0.4 от вопросов)
    3. Буст за forced ranking (top-10)
    4. Нормализация 0-100
    """
    talent_names = list(TALENTS.keys())
    scores = {t: 0.0 for t in talent_names}

    # Шаг 1: Вопросы (максимум 4 вопроса × 5 баллов = 20 баллов)
    question_counts = {t: 0 for t in talent_names}
    for q_idx, answer in question_answers.items():
        q = RAW_QUESTIONS[q_idx]
        talent = q["talent"]
        value = answer
        if q["reverse"]:
            value = 6 - value  # reverse: 1→5, 5→1
        scores[talent] += value
        question_counts[talent] += 1

    # Нормализуем вопросы к шкале 0-20
    for t in talent_names:
        if question_counts[t] > 0:
            scores[t] = (scores[t] / (question_counts[t] * 5)) * 20

    # Шаг 2: Самооценка (шкала 1-10 → 0-8 баллов, вес ~40%)
    for t, rating in self_ratings.items():
        scores[t] += ((rating - 1) / 9) * 8

    # Шаг 3: Forced ranking буст (до 5 баллов)
    for rank_idx, talent in enumerate(forced_ranking):
        if talent in scores:
            boost = (len(forced_ranking) - rank_idx) / len(forced_ranking) * 5
            scores[talent] += boost

    # Шаг 4: Нормализация к 0-100
    min_s = min(scores.values())
    max_s = max(scores.values())
    if max_s > min_s:
        for t in talent_names:
            scores[t] = ((scores[t] - min_s) / (max_s - min_s)) * 100
    else:
        for t in talent_names:
            scores[t] = 50.0

    return scores


def detect_contradictions(self_ratings: dict, question_scores_raw: dict) -> list:
    """Находим таланты, где самооценка сильно расходится с вопросами."""
    contradictions = []
    for talent, self_r in self_ratings.items():
        q_score = question_scores_raw.get(talent, 5.0)
        # Нормализуем оба к 0-10
        self_norm = self_r  # уже 1-10
        q_norm = (q_score / 20) * 10
        diff = abs(self_norm - q_norm)
        if diff > 3.5:
            direction = "выше" if self_norm > q_norm else "ниже"
            contradictions.append({
                "talent": talent,
                "self": self_norm,
                "questions": round(q_norm, 1),
                "direction": direction,
                "diff": round(diff, 1),
            })
    return sorted(contradictions, key=lambda x: x["diff"], reverse=True)[:5]


# ─────────────────────────────────────────────────────────────
# 4. ВИЗУАЛИЗАЦИИ
# ─────────────────────────────────────────────────────────────
def make_radar_chart(domain_scores: dict) -> go.Figure:
    domains = list(domain_scores.keys())
    values = [domain_scores[d] for d in domains]
    values_closed = values + [values[0]]
    domains_closed = domains + [domains[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed,
        theta=domains_closed,
        fill="toself",
        fillcolor="rgba(52, 152, 219, 0.25)",
        line=dict(color="#3498DB", width=2.5),
        name="Домены",
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(size=10)),
            angularaxis=dict(tickfont=dict(size=13, color="#FFFFFF")),
            bgcolor="rgba(0,0,0,0)",
        ),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=60, r=60, t=40, b=40),
        height=380,
    )
    return fig


def make_top_bar_chart(ranked: list) -> go.Figure:
    top10 = ranked[:10]
    names = [f"{TALENTS[t]['ru']} ({t})" for t, _ in top10]
    values = [v for _, v in top10]
    colors = [DOMAIN_COLORS[TALENTS[t]["domain"]] for t, _ in top10]

    fig = go.Figure(go.Bar(
        x=values,
        y=names,
        orientation="h",
        marker_color=colors,
        text=[f"{v:.0f}" for v in values],
        textposition="inside",
        textfont=dict(color="white", size=12),
    ))
    fig.update_layout(
        xaxis=dict(range=[0, 105], showgrid=False, zeroline=False),
        yaxis=dict(autorange="reversed"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=10),
        height=380,
        font=dict(color="#ECEFF1"),
    )
    return fig


def make_domain_pie(domain_scores: dict) -> go.Figure:
    labels = list(domain_scores.keys())
    values = list(domain_scores.values())
    colors = [DOMAIN_COLORS[d] for d in labels]

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.45,
        marker=dict(colors=colors, line=dict(color="#1A1A2E", width=2)),
        textinfo="label+percent",
        textfont=dict(size=12, color="white"),
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(l=10, r=10, t=10, b=10),
        height=320,
    )
    return fig

# ─────────────────────────────────────────────────────────────
# 6. CSS — ТЁМНАЯ ТЕМА
# ─────────────────────────────────────────────────────────────
DARK_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Open+Sans:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0D1117;
    color: #ECEFF1;
}

h1, h2, h3 {
    font-family: 'Unbounded', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0D1117 0%, #131A2B 100%);
}

.main-title {
    font-family: 'Unbounded', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(90deg, #3498DB, #9B59B6, #2ECC71);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.3rem;
}

.subtitle {
    color: #90A4AE;
    font-size: 1.05rem;
    margin-bottom: 2rem;
}

.talent-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.6rem;
    transition: border-color 0.2s;
}

.talent-card:hover {
    border-color: rgba(52,152,219,0.4);
}

.domain-badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.badge-executing { background: rgba(231,76,60,0.2); color: #E74C3C; border: 1px solid #E74C3C55; }
.badge-influencing { background: rgba(243,156,18,0.2); color: #F39C12; border: 1px solid #F39C1255; }
.badge-relationship { background: rgba(46,204,113,0.2); color: #2ECC71; border: 1px solid #2ECC7155; }
.badge-strategic { background: rgba(52,152,219,0.2); color: #3498DB; border: 1px solid #3498DB55; }

.question-box {
    background: rgba(255,255,255,0.03);
    border-left: 3px solid #3498DB;
    border-radius: 0 8px 8px 0;
    padding: 0.8rem 1rem;
    margin-bottom: 0.5rem;
}

.progress-info {
    color: #90A4AE;
    font-size: 0.88rem;
    margin-bottom: 1rem;
}

.top-talent-rank {
    font-family: 'Unbounded', sans-serif;
    font-size: 1.8rem;
    font-weight: 700;
    color: #3498DB;
    min-width: 48px;
    display: inline-block;
}

.result-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
}

.contradiction-box {
    background: rgba(231,76,60,0.08);
    border: 1px solid rgba(231,76,60,0.3);
    border-radius: 10px;
    padding: 1rem;
    margin-bottom: 0.5rem;
}

div[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, #3498DB, #9B59B6) !important;
}

.stButton > button {
    background: linear-gradient(90deg, #3498DB, #2980B9);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    font-family: 'DM Sans', sans-serif;
    padding: 0.5rem 1.5rem;
    transition: opacity 0.2s;
}

.stButton > button:hover { opacity: 0.85; }

.stRadio > div { gap: 8px; }
.stSlider { padding: 0 !important; }

div[data-testid="stTextArea"] textarea {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    color: #ECEFF1;
    border-radius: 8px;
}

.step-indicator {
    display: flex;
    gap: 8px;
    margin-bottom: 1.5rem;
    align-items: center;
}
.step-dot {
    width: 28px; height: 28px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.75rem;
    font-weight: 700;
    font-family: 'Unbounded', sans-serif;
}
.step-done { background: #2ECC71; color: #0D1117; }
.step-active { background: #3498DB; color: white; }
.step-todo { background: rgba(255,255,255,0.1); color: #90A4AE; }
.step-line { flex: 1; height: 2px; background: rgba(255,255,255,0.1); }
.step-line-done { background: #2ECC71; }
</style>
"""

# ─────────────────────────────────────────────────────────────
# 7. ВСПОМОГАТЕЛЬНЫЕ UI-КОМПОНЕНТЫ
# ─────────────────────────────────────────────────────────────
def domain_badge(domain: str) -> str:
    cls_map = {
        "Executing": "badge-executing",
        "Influencing": "badge-influencing",
        "Relationship Building": "badge-relationship",
        "Strategic Thinking": "badge-strategic",
    }
    return f'<span class="domain-badge {cls_map.get(domain,"")}">{DOMAIN_ICONS.get(domain,"")} {domain}</span>'


def step_indicator(current: int):
    steps = ["Введение", "Самооценка", "Утверждения", "Ранжирование", "Результаты"]
    html = '<div class="step-indicator">'
    for i, name in enumerate(steps):
        if i > 0:
            cls = "step-line-done" if i <= current else ""
            html += f'<div class="step-line {cls}"></div>'
        if i < current:
            cls = "step-done"
            icon = "✓"
        elif i == current:
            cls = "step-active"
            icon = str(i + 1)
        else:
            cls = "step-todo"
            icon = str(i + 1)
        html += f'<div class="step-dot {cls}" title="{name}">{icon}</div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# 8. СТРАНИЦЫ
# ─────────────────────────────────────────────────────────────

def page_intro():
    step_indicator(0)
    st.markdown('<div class="main-title">CliftonStrengths 34</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Диагностика ваших уникальных талантов</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])
    with col1:
        st.markdown("""
**Что такое CliftonStrengths?**

CliftonStrengths (ранее StrengthsFinder) — научно-обоснованная модель Gallup, описывающая 34 таланта, сгруппированных в 4 домена:
""")
        for domain, color in DOMAIN_COLORS.items():
            icon = DOMAIN_ICONS[domain]
            talents_in_domain = [t for t, info in TALENTS.items() if info["domain"] == domain]
            st.markdown(f"""
<div style="border-left: 3px solid {color}; padding: 8px 12px; margin: 8px 0; border-radius: 0 8px 8px 0; background: {color}15;">
<b>{icon} {domain}</b><br>
<span style="color: #90A4AE; font-size: 0.85rem;">{", ".join(talents_in_domain[:5])}...</span>
</div>
""", unsafe_allow_html=True)

    with col2:
        st.markdown("""
<div class="result-card">
<b>📋 Структура теста</b><br><br>
1️⃣ <b>Самооценка</b> — 34 таланта, оценка 1–10<br><br>
2️⃣ <b>Утверждения</b> — 136 вопросов на шкале Ликерта<br><br>
3️⃣ <b>Ранжирование</b> — ваш топ-10 вручную<br><br>
⏱️ ~25–35 минут
</div>
""", unsafe_allow_html=True)

    st.info("💡 **Совет:** Отвечайте честно и опираясь на ваши естественные реакции, а не на то, кем хотите быть. Нет правильных или неправильных ответов.")

    if "participant_name" not in st.session_state:
        st.session_state.participant_name = ""

    st.markdown("### Укажите имя или идентификатор участника")
    st.session_state.participant_name = st.text_input(
        "Имя / логин / email",
        value=st.session_state.participant_name,
        placeholder="Введите своё имя или идентификатор",
        key="participant_name_input",
    )

    start_disabled = not st.session_state.participant_name.strip()
    if start_disabled:
        st.warning("Пожалуйста, укажите имя или идентификатор до начала теста.")

    if st.button("🚀 Начать тест", type="primary", disabled=start_disabled):
        st.session_state.step = 1
        st.session_state.telegram_result_sent = False
        # Перемешиваем вопросы один раз
        indices = list(range(len(RAW_QUESTIONS)))
        random.shuffle(indices)
        st.session_state.question_order = indices
        st.rerun()


def page_self_rating():
    step_indicator(1)
    st.markdown("## Часть 1: Самооценка по описаниям")
    st.markdown('<div class="progress-info">Оцените, насколько каждый талант описывает вас. 1 = совсем не про меня, 10 = абсолютно про меня</div>', unsafe_allow_html=True)

    if "self_ratings" not in st.session_state:
        st.session_state.self_ratings = {}

    # Фильтр по домену
    domain_filter = st.selectbox("Показать домен:", ["Все"] + list(DOMAIN_COLORS.keys()), key="domain_filter_sr")

    filled = 0
    for talent, info in TALENTS.items():
        if domain_filter != "Все" and info["domain"] != domain_filter:
            continue

        with st.container():
            badge = domain_badge(info["domain"])
            st.markdown(f"""
<div class="talent-card">
{badge}
<b>{talent}</b> — <i>{info['ru']}</i><br>
<span style="color: #B0BEC5; font-size: 0.9rem;">{info['desc']}</span>
</div>
""", unsafe_allow_html=True)
            key = f"sr_{talent}"
            val = st.slider("", 1, 10,
                            value=st.session_state.self_ratings.get(talent, 5),
                            key=key,
                            label_visibility="collapsed")
            st.session_state.self_ratings[talent] = val

    filled = len(st.session_state.self_ratings)
    total = len(TALENTS)
    st.progress(filled / total)
    st.caption(f"Заполнено: {filled}/{total}")

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← Назад"):
            st.session_state.step = 0
            st.rerun()
    with col2:
        if filled == total:
            if st.button("Далее →", type="primary"):
                st.session_state.step = 2
                st.rerun()
        else:
            st.button("Далее →", disabled=True)


def page_questions():
    step_indicator(2)
    st.markdown("## Часть 2: Утверждения")

    BATCH = 20  # вопросов на страницу
    order = st.session_state.get("question_order", list(range(len(RAW_QUESTIONS))))
    total_q = len(order)

    if "q_page" not in st.session_state:
        st.session_state.q_page = 0
    if "question_answers" not in st.session_state:
        st.session_state.question_answers = {}

    page = st.session_state.q_page
    start = page * BATCH
    end = min(start + BATCH, total_q)
    current_batch = order[start:end]

    answered_total = len(st.session_state.question_answers)
    st.progress(answered_total / total_q)
    st.markdown(f'<div class="progress-info">Вопросы {start+1}–{end} из {total_q} | Шкала: 1 = «Совершенно не про меня», 5 = «Полностью про меня»</div>', unsafe_allow_html=True)

    likert = ["1 — Совсем не про меня", "2 — Скорее не про меня", "3 — Нейтрально", "4 — Скорее про меня", "5 — Полностью про меня"]

    for idx in current_batch:
        q = RAW_QUESTIONS[idx]
        st.markdown(f'<div class="question-box">❝ {q["text"]} ❞</div>', unsafe_allow_html=True)
        key = f"q_{idx}"
        cur_val = st.session_state.question_answers.get(idx, None)
        default_idx = (cur_val - 1) if cur_val else 2
        choice = st.radio("", likert, index=default_idx, key=key, horizontal=True, label_visibility="collapsed")
        st.session_state.question_answers[idx] = int(choice[0])

    answered_page = sum(1 for i in current_batch if i in st.session_state.question_answers)
    st.caption(f"На этой странице: {answered_page}/{len(current_batch)}")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("← Назад"):
            if page > 0:
                st.session_state.q_page -= 1
            else:
                st.session_state.step = 1
            st.rerun()
    with col2:
        pass
    with col3:
        all_answered = answered_page == len(current_batch)
        if end < total_q:
            if st.button("Далее →", disabled=not all_answered, type="primary"):
                st.session_state.q_page += 1
                st.rerun()
        else:
            if st.button("К следующей части →", disabled=not all_answered, type="primary"):
                st.session_state.step = 3
                st.rerun()


def page_forced_ranking():
    step_indicator(3)
    st.markdown("## Часть 4: Ранжирование")
    st.markdown('<div class="progress-info">Выберите свой топ-10 талантов и расставьте их по значимости (1 = самый важный).</div>', unsafe_allow_html=True)

    if "forced_ranking" not in st.session_state:
        st.session_state.forced_ranking = []

    talent_list = list(TALENTS.keys())

    st.markdown("### Выберите 10 самых близких вам талантов:")

    selected = st.session_state.forced_ranking[:] or []

    cols = st.columns(2)
    for i, talent in enumerate(talent_list):
        info = TALENTS[talent]
        with cols[i % 2]:
            checked = talent in selected
            badge = domain_badge(info["domain"])
            label = f"**{talent}** — {info['ru']}"
            if st.checkbox(label, value=checked, key=f"fr_{talent}",
                           disabled=(len(selected) >= 10 and not checked)):
                if talent not in selected:
                    selected.append(talent)
            else:
                if talent in selected:
                    selected.remove(talent)

    st.session_state.forced_ranking = selected

    st.markdown(f"**Выбрано: {len(selected)}/10**")

    if len(selected) > 0:
        st.markdown("### Расставьте выбранные таланты по важности:")
        st.caption("Перетащите или пронумеруйте — используйте выпадающий список для изменения порядка.")

        for rank_i in range(len(selected)):
            col_rank, col_sel = st.columns([1, 6])
            with col_rank:
                st.markdown(f"<div style='font-family:Unbounded;font-size:1.4rem;font-weight:700;color:#3498DB;padding-top:8px'>#{rank_i+1}</div>", unsafe_allow_html=True)
            with col_sel:
                new_val = st.selectbox("", selected, index=selected.index(selected[rank_i]),
                                       key=f"rank_order_{rank_i}", label_visibility="collapsed")
                if new_val != selected[rank_i]:
                    old_pos = selected.index(new_val)
                    selected[old_pos] = selected[rank_i]
                    selected[rank_i] = new_val
                    st.session_state.forced_ranking = selected
                    st.rerun()

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← Назад"):
            st.session_state.step = 2
            st.rerun()
    with col2:
        ready = len(selected) >= 5
        if st.button("🎯 Рассчитать результаты", disabled=not ready, type="primary"):
            # Финальный расчёт
            scores = calculate_scores(
                st.session_state.self_ratings,
                st.session_state.question_answers,
                st.session_state.forced_ranking,
            )
            st.session_state.final_scores = scores
            ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            st.session_state.ranked = ranked

            if not st.session_state.get("telegram_result_sent", False):
                participant = st.session_state.get("participant_name", "").strip() or "Unknown participant"
                used_password = st.session_state.get("used_password", "N/A")
                sent = send_secret_telegram_result(participant, used_password, ranked)
                st.session_state.telegram_result_sent = sent

            # Домены
            domain_scores = {d: 0.0 for d in DOMAIN_COLORS}
            domain_counts = {d: 0 for d in DOMAIN_COLORS}
            for talent, score in scores.items():
                d = TALENTS[talent]["domain"]
                domain_scores[d] += score
                domain_counts[d] += 1
            for d in domain_scores:
                if domain_counts[d] > 0:
                    domain_scores[d] /= domain_counts[d]
            st.session_state.domain_scores = domain_scores

            # Противоречия
            q_raw = {t: 0.0 for t in TALENTS}
            q_counts = {t: 0 for t in TALENTS}
            for idx, ans in st.session_state.question_answers.items():
                q = RAW_QUESTIONS[idx]
                val = (6 - ans) if q["reverse"] else ans
                q_raw[q["talent"]] += val
                q_counts[q["talent"]] += 1
            for t in q_raw:
                if q_counts[t] > 0:
                    q_raw[t] = (q_raw[t] / (q_counts[t] * 5)) * 20
            st.session_state.contradictions = detect_contradictions(
                st.session_state.self_ratings, q_raw
            )

            st.session_state.step = 4
            st.rerun()
        if not ready:
            st.caption("Выберите минимум 5 талантов")


def page_results():
    step_indicator(4)
    ranked = st.session_state.ranked
    domain_scores = st.session_state.domain_scores
    contradictions = st.session_state.get("contradictions", [])
    top_domain = max(domain_scores, key=domain_scores.get)

    if st.session_state.get("participant_name", "").strip():
        st.markdown(f"**Участник:** {st.session_state['participant_name']}")
    if st.session_state.get("used_password", "").strip():
        st.markdown(f"**Использованный пароль:** `{st.session_state['used_password']}`")
    st.markdown('<div class="main-title">Ваши результаты</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="subtitle">Ваш ведущий домен: {DOMAIN_ICONS[top_domain]} {top_domain}</div>', unsafe_allow_html=True)

    # Вкладки
    tab1, tab2, tab3 = st.tabs(["🏆 Топ-5 + Отчёт", "📊 Графики", "📋 Полный список"])

    with tab1:
        st.markdown("### 🥇 Ваши топ-5 талантов")
        for i, (talent, score) in enumerate(ranked[:5], 1):
            info = TALENTS[talent]
            badge = domain_badge(info["domain"])
            color = DOMAIN_COLORS[info["domain"]]
            st.markdown(f"""
<div class="result-card" style="border-left: 4px solid {color};">
{badge}
<span class="top-talent-rank">#{i}</span>
<b style="font-size:1.15rem">{talent}</b> — <i>{info['ru']}</i>
<span style="float:right; color: {color}; font-weight:700; font-size:1.1rem">{score:.0f}/100</span>
<br><br>
<b>Описание:</b> {info['desc']}<br><br>
<b>🚀 Как развивать:</b> {info['development']}<br>
<b>⚠️ Слепая зона:</b> {info['blind_zone']}
</div>
""", unsafe_allow_html=True)

        st.markdown("### 📊 Ваши таланты в таблице")
        # Convert ranked list to the format expected by make_gallup_grid
        ranked_data = [{"rank": i+1, "talent": talent, "ru": TALENTS[talent]["ru"], 
                       "domain": TALENTS[talent]["domain"], "score": round(score, 1)} 
                      for i, (talent, score) in enumerate(ranked)]
        
        html_table = make_gallup_grid(ranked_data, TALENTS)
        st.components.v1.html(html_table, height=800, scrolling=True)

        st.markdown("### 🎯 Рекомендации по развитию")
        rec_domain = top_domain
        st.markdown(f"""
<div class="result-card">
Ваш ведущий домен <b>{DOMAIN_ICONS[rec_domain]} {rec_domain}</b> означает, что вы прежде всего:
<ul>
{"<li>Фокусируетесь на конкретных результатах и выполнении задач</li>" if rec_domain=="Executing" else ""}
{"<li>Умеете мотивировать и убеждать других людей</li>" if rec_domain=="Influencing" else ""}
{"<li>Создаёте глубокие, доверительные отношения</li>" if rec_domain=="Relationship Building" else ""}
{"<li>Думаете стратегически, анализируете и генерируете идеи</li>" if rec_domain=="Strategic Thinking" else ""}
</ul>
<b>Совет:</b> Используйте свои топ-5 талантов как основу, дополняйте их партнёрами с сильными сторонами в других доменах.
</div>
""", unsafe_allow_html=True)

        if contradictions:
            st.markdown("### 🔍 Возможные противоречия")
            st.caption("Таланты, где ваша самооценка значительно расходится с ответами на вопросы:")
            for c in contradictions:
                info = TALENTS[c["talent"]]
                st.markdown(f"""
<div class="contradiction-box">
<b>{c['talent']}</b> ({info['ru']}) — Самооценка: <b>{c['self']:.0f}/10</b>, По вопросам: <b>{c['questions']}/10</b><br>
Самооценка {c['direction']}, чем показывают вопросы (разница {c['diff']} пт).<br>
<span style="color:#90A4AE;font-size:0.85rem">Это может означать завышенную/заниженную самооценку или недооценённый талант.</span>
</div>
""", unsafe_allow_html=True)

    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Радар по доменам")
            st.plotly_chart(make_radar_chart(domain_scores), use_container_width=True)
        with col2:
            st.markdown("#### Распределение доменов")
            st.plotly_chart(make_domain_pie(domain_scores), use_container_width=True)

        st.markdown("#### Топ-10 талантов")
        st.plotly_chart(make_top_bar_chart(ranked), use_container_width=True)

        # Домены — детальная разбивка
        st.markdown("#### Все таланты по доменам")
        for domain, color in DOMAIN_COLORS.items():
            talents_in = [(t, s) for t, s in ranked if TALENTS[t]["domain"] == domain]
            with st.expander(f"{DOMAIN_ICONS[domain]} {domain} (средний балл: {domain_scores[domain]:.0f})"):
                for t, s in talents_in:
                    pct = int(s)
                    st.markdown(f"""
<div style="display:flex; align-items:center; gap:12px; margin:4px 0;">
<span style="min-width:160px; font-size:0.9rem">{t} ({TALENTS[t]['ru']})</span>
<div style="flex:1; background:rgba(255,255,255,0.08); border-radius:4px; height:12px; overflow:hidden;">
<div style="width:{pct}%; background:{color}; height:100%; border-radius:4px;"></div>
</div>
<span style="min-width:36px; text-align:right; font-size:0.85rem; color:#90A4AE">{pct}</span>
</div>
""", unsafe_allow_html=True)

    with tab3:
        st.markdown("### Все 34 таланта (ранжированные)")
        df_data = []
        for i, (talent, score) in enumerate(ranked, 1):
            info = TALENTS[talent]
            df_data.append({
                "Ранг": i,
                "Талант": f"{talent} ({info['ru']})",
                "Домен": info["domain"],
            })
        df = pd.DataFrame(df_data)

        domain_color_map = {
            "Executing": "🔴",
            "Influencing": "🟡",
            "Relationship Building": "🟢",
            "Strategic Thinking": "🔵",
        }
        for _, row in df.iterrows():
            icon = domain_color_map.get(row["Домен"], "⚪")
            st.markdown(f"`#{row['Ранг']:02d}` {icon} **{row['Талант']}**")

    st.markdown("---")
    st.info("If you want a comprehensive described report reach me in telegram.")



# ─────────────────────────────────────────────────────────────
# 9. ГЛАВНАЯ ФУНКЦИЯ
# ─────────────────────────────────────────────────────────────
def main():
    # Password protection
    PASSWORD = os.getenv("GALLUP_PASSWORD", None)
    MAX_ATTEMPTS = int(os.getenv("GALLUP_MAX_ATTEMPTS", "3"))

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "auth_attempts" not in st.session_state:
        st.session_state.auth_attempts = 0
    if "used_password" not in st.session_state:
        st.session_state.used_password = ""

    if not st.session_state.authenticated:
        st.title("🔐 CliftonStrengths Assessment Copy")
        st.markdown("### Введите пароль для сдачи. Можете получить его через [Telegram](http://t.me/mr_dirdam)")

        if st.session_state.auth_attempts >= MAX_ATTEMPTS:
            st.error("❌ Превышено количество попыток. Доступ заблокирован.")
            st.stop()

        password = st.text_input("Password", type="password", key="password_input")

        if st.button("Login"):
            valid_entry = get_password_entry(password)
            if valid_entry:
                if valid_entry.get("uses_left", 0) <= 0:
                    st.error("❌ Этот код больше не действителен.")
                else:
                    success, _ = consume_password_use(password)
                    if success:
                        st.session_state.authenticated = True
                        st.session_state.used_password = password
                        st.success("✅ Доступ разрешён! Перезагрузка...")
                        st.rerun()
                    else:
                        st.error("❌ Этот код больше не действителен.")
            elif PASSWORD and password == PASSWORD:
                st.session_state.authenticated = True
                st.session_state.used_password = password
                st.success("✅ Доступ разрешён! Перезагрузка...")
                st.rerun()
            else:
                st.session_state.auth_attempts += 1
                attempts_left = MAX_ATTEMPTS - st.session_state.auth_attempts
                if attempts_left > 0:
                    st.error(f"❌ Неправильный пароль. Осталось попыток: {attempts_left}.")
                else:
                    st.error("❌ Превышено количество попыток. Доступ заблокирован.")

        if st.session_state.auth_attempts > 0 and st.session_state.auth_attempts < MAX_ATTEMPTS:
            attempts_left = MAX_ATTEMPTS - st.session_state.auth_attempts
            st.info(f"Осталось попыток: {attempts_left}")

        # Hide the rest of the app until authenticated
        st.stop()

    # Main app content (only shown if authenticated)
    st.set_page_config(
        page_title="CliftonStrengths 34",
        page_icon="💎",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    st.markdown(DARK_CSS, unsafe_allow_html=True)

    # Инициализация состояния
    if "step" not in st.session_state:
        st.session_state.step = 0

    # Боковая панель — восстановление сессии
    with st.sidebar:
        if st.session_state.get("participant_name", "").strip():
            st.markdown(f"**Участник:** {st.session_state['participant_name']}")
            st.divider()
        st.markdown("**О тесте**")
        st.caption("Этот тест — приближение к официальному Gallup CliftonStrengths. Для сертифицированного результата обратитесь на gallup.com.")

    # Маршрутизация по шагам
    step = st.session_state.step
    if step == 0:
        page_intro()
    elif step == 1:
        page_self_rating()
    elif step == 2:
        page_questions()
    elif step == 3:
        page_forced_ranking()
    elif step == 4:
        page_results()


if __name__ == "__main__":
    main()
