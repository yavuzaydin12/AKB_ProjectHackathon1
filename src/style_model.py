import google.generativeai as genai
import config
from personas import PersonaManager
from pathlib import Path
import random

genai.configure(api_key=config.GOOGLE_API_KEY)
model = genai.GenerativeModel(config.GOOGLE_MODEL)

base_dir = Path(__file__).resolve().parent.parent
data_dir = base_dir / "data"
persona_manager = PersonaManager(data_dir)

def generate_post_sync(persona_id: str, topic: str) -> str:
    persona = persona_manager.get_persona_by_id(persona_id)
    if not persona:
        return "Ошибка: персона не найдена."

    sample_text = "\n\n".join(random.sample(persona.sample_posts, min(3, len(persona.sample_posts))))

    prompt = (f"""
    Ты должен писать строго как персона: {persona.name}.

    === СТИЛЬ ПЕРСОНЫ ===
    • язык: используй тот же язык, что и персона.
    • длина предложений, тон, формат и пунктуация — копируй.
    • если персона обычно использует эмодзи — используй столько же и такие же по роли.
    • если персона НЕ использует эмодзи — не используй их вообще.
    • копируй уровень ошибок, сленг, обращение к аудитории, форму повествования.

    === ПРИМЕРЫ ПОСТОВ ПЕРСОНЫ ===
    {sample_text}

    === ТВОЯ ЗАДАЧА ===
    Напиши новый пост на тему: "{topic}"

    Правила:
    1. Не копируй существующие посты, создай новый.
    2. Сохраняй тон, сленг, стиль, структуру, длину и особенности речи.
    3. Если тема затрагивает родину, происхождение, город или страну,
       используй именно те, что используются персонажем.
    4. НЕ добавляй больше эмодзи, чем у персоны. Если их мало — ставь мало. Если их нет в постах в целом - не пиши их.
    5. НЕ исправляй язык персоны — сохраняй ошибки, пунктуацию и стиль.
    6. Следи за знаками препинания, если пишет одно тире пиши одно, если 2 то два.
    7. Смотри на увлечения персоны, если он астролог значит он ее хорошо понимает, если он физрук то персона понимает много в спорте.
    """ )

    try:
        response = model.generate_content(prompt)

        if hasattr(response, "text"):
            return response.text
        elif hasattr(response, "candidates"):
            return response.candidates[0].content.parts[0].text
        else:
            return "Ошибка: модель не вернула текст."

    except Exception as e:
        return f"Ошибка генерации поста: {e}"
