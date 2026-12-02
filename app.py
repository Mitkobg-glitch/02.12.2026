import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Помощник на учители", layout="wide")
st.title("Помощник на учители")

if "lessons" not in st.session_state:
    st.session_state.lessons = []

if "grades" not in st.session_state:
    st.session_state.grades = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {
            "role": "assistant",
            "content": "Здравейте! Аз съм вашият помощник. Мога да ви помогна с идеи за уроци, задачи, критерии за оценяване или план на час.",
        }
    ]

tab1, tab2, tab3 = st.tabs(["Уроци", "Ученици и оценки", "Чатбот"])

with tab1:
    st.header("Въвеждане на уроци")

    with st.form("lesson_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            subject = st.text_input("Предмет", placeholder="Напр. Математика, Информатика, История")
            grade_level = st.text_input("Клас", placeholder="Напр. 9.а")
        with col2:
            topic = st.text_input("Тема на урока", placeholder="Напр. Линейни функции")
            lesson_date = st.date_input("Дата")

        notes = st.text_area("Бележки / цели на урока", placeholder="Кратък план, домашна или важни акценти...")
        submitted_lesson = st.form_submit_button("Запази урока")

        if submitted_lesson:
            if subject.strip() and topic.strip():
                st.session_state.lessons.append(
                    {
                        "Дата": str(lesson_date),
                        "Клас": grade_level.strip(),
                        "Предмет": subject.strip(),
                        "Тема": topic.strip(),
                        "Бележки": notes.strip(),
                    }
                )
                st.success("Урокът е добавен!")
            else:
                st.warning("Моля, въведете поне предмет и тема на урока.")

    st.subheader("Списък с въведени уроци")
    if st.session_state.lessons:
        st.dataframe(pd.DataFrame(st.session_state.lessons), use_container_width=True)
    else:
        st.info("Все още няма въведени уроци.")

with tab2:
    st.header("Въвеждане на ученици и оценки")

    lesson_options = [
        f"{item['Клас']} | {item['Предмет']} – {item['Тема']}"
        for item in st.session_state.lessons
    ]

    with st.form("grade_form", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            student_name = st.text_input("Име на ученика", placeholder="Напр. Иван Петров")
        with col2:
            score = st.number_input("Оценка (2.00 – 6.00)", min_value=2.0, max_value=6.0, value=5.5, step=0.25)
        with col3:
            if lesson_options:
                selected_lesson = st.selectbox("Свързан урок", lesson_options)
            else:
                selected_lesson = st.text_input("Тема / изпитване", placeholder="Напр. Контролна работа №1")

        comment = st.text_input("Коментар към оценката", placeholder="По избор...")
        submitted_grade = st.form_submit_button("Добави оценка")

        if submitted_grade:
            if student_name.strip():
                st.session_state.grades.append(
                    {
                        "Ученик": student_name.strip(),
                        "Урок / Изпитване": selected_lesson,
                        "Оценка": float(score),
                        "Коментар": comment.strip(),
                    }
                )
                st.success("Оценката е записана!")
            else:
                st.warning("Моля, въведете име на ученика.")

    st.subheader("Дневник с оценки")
    if st.session_state.grades:
        grades_df = pd.DataFrame(st.session_state.grades)
        st.dataframe(grades_df, use_container_width=True)

        avg_by_student = (
            grades_df.groupby("Ученик", as_index=False)["Оценка"]
            .mean()
            .round(2)
            .rename(columns={"Оценка": "Среден успех"})
        )
        st.subheader("Среден успех по ученик")
        st.dataframe(avg_by_student, use_container_width=True)
    else:
        st.info("Все още няма въведени оценки.")

with tab3:
    st.header("Чатбот помощник за учители")

    api_key = st.text_input(
        "Gemini API ключ (по избор)",
        type="password",
        value=os.getenv("GEMINI_API_KEY", ""),
        help="Ако оставите празно, ботът ще дава готови шаблони.",
    )

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_prompt = st.chat_input("Попитайте за план на урок, тест, задача или съвет...")

    if user_prompt:
        st.session_state.chat_history.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.write(user_prompt)

        reply = ""
        if api_key.strip():
            try:
                from google import genai

                client = genai.Client(api_key=api_key.strip())
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=(
                        "Ти си полезен асистент за учители на български език. "
                        "Отговаряй ясно, структурирано и практично.\n\n"
                        f"Въпрос на учителя: {user_prompt}"
                    ),
                )
                reply = response.text or "Не успях да генерирам отговор."
            except Exception as e:
                reply = f"Възникна грешка при връзката с AI: {e}"
        else:
            reply = (
                f"Получих въпроса ви: **„{user_prompt}“**\n\n"
                "Предлагам следната структура за работа:\n"
                "1. **Цел на часа (5 мин):** Кратко въведение и актуализиране на стари знания.\n"
                "2. **Нов материал (20 мин):** Основни понятия + 1–2 конкретни примера.\n"
                "3. **Практика (15 мин):** Задачи за работа по двойки или индивидуално.\n"
                "4. **Обобщение и домашна (5 мин):** Изводи и кратка задача за затвърждаване.\n\n"
                "*Съвет: Въведете Gemini API ключ по-горе, за да получавате напълно персонализирани отговори.*"
            )

        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.write(reply)
