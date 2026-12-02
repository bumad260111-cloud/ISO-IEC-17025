import streamlit as st
import pandas as pd
from datetime import datetime
import os

JOURNAL_FILE = "journal_vlkya.csv"

st.set_page_config(page_title="ВЛКЯ ВДМРВ (ISO 17025)", layout="wide", page_icon="🔬")

st.title("🔬 Журнал ВЛКЯ та Генератор документів (ДСТУ ISO/IEC 17025)")
st.caption("Відділ досліджень матеріалів, речовин і виробів — Миколаївський НДЕКЦ МВС")

STANDARD_ACTIONS = [
    "Призупинено дослідження серії експертних проваджень до з’ясування причин та усунення відхилення",
    "Проведено технічне обслуговування (ТО) газової лінії та перевірено тиск/потоки газів",
    "Виконано заміну септи інжектора",
    "Виконано обрізку або заміну хроматографічної колонки",
    "Проведено повторне калібрування приладу / побудову калібрувальної залежності",
    "Виконано тест autotune та перевірено вакуум / герметичність газових з’єднань і фітингів",
    "Перевірено термін придатності, умови зберігання та чистоту стандартного зразка (СЗ) або реактивів",
    "Виконано повторний контрольний запуск СЗ та повторний аналіз серії після підтвердження стабільності",
    "Перевірено відсутність дрейфу сигналу/базової лінії, стабільність розчинів та однорідність контрольної проби/СЗ"
]

REFERENCE_CATEGORIES = [
    "Сертифікований / первинний СЗ (атестоване значення, паспорт/сертифікат, термін придатності)",
    "Робочий / вторинний СЗ або контрольна проба (перевірка придатності/дрейфу)",
    "Референтний матеріал / колекція / реактив належної чистоти",
    "Обладнання / верифікаційний еталон / холоста проба"
]

SPECIALTIES = [
    "8.6 Дослідження НЗПРАП; 8.15 дослідження СОР",
    "8.7 Дослідження спиртовмісних сумішей",
    "8.11 Дослідження речовин хімічних виробництв та спеціальних хімічних речовин",
    "8.14 Дослідження спеціальних хімічних речовин",
    "5.1 Дослідження вибухових речовин, продуктів вибуху та пострілу",
    "8.1 Дослідження лакофарбових матеріалів і покрить",
    "8.9 Дослідження металів і сплавів",
    "8.4 Дослідження нафтопродуктів і пально-мастильних матеріалів",
    "8.3 Дослідження волокнистих матеріалів і виробів з них"
]

METHODS = [
    "Газова хромато-мас-спектрометрія (Gas chromatography with mass spectrometry)",
    "ІЧ-Фурьє спектрометрія (Fourier transform infrared spectrometry)",
    "Газова хроматографія з полуменево-іонизаційним детектором (Gas chromatography with flame ionization detection)",
    "Тонкошарова хроматографія (Thin layer chromatography)",
    "Капельні/кольорові реакції (Colour test)",
    "Імунохроматографічний аналіз (Immunoassay-based handheld diagnostic techniques)",
    "Рідинна хроматографія з УФ-детектуванням (Liquid chromatography with ultraviolet detection)",
    "Газова хроматографія з азотно-фосфорним детектором (Gas chromatography with nitrogen-phosphorous detection)",
    "Газова хроматографія з ІЧ-детектором (Gas chromatography with infrared detection)",
    "Спектрофотометрія у видимій та УФ-областях (Spectrophotometry (visible, UV))",
    "Спектроскопія ядерного магнітного резонансу (Nuclear magnetic resonance spectroscopy)",
    "Мікрокристалоскопічний аналіз (Microcrystal test)",
    "Рідинна хромато-мас-спектрометрія (Liquid chromatography with mass spectrometry)",
    "Рідинна хромато-тандемна мас-спектрометрія (Liquid chromatography with tandem mass spectrometry)",
    "Капілярний електрофорез (Capillary electrophoresis)",
    "Раманівська спектроскопія (Raman spectroscopy)",
    "Спектрометрія рухливості іонів (Ion mobility spectrometry)",
    "Інші методи (Others (specify))"
]

EXPERTS = [
    "Заноха Олександр",
    "Будак Євгеній",
    "Башков Олександр",
    "Шульган Тамара",
    "Шелар Євген",
    "Барановська Катерина",
    "Загороднюк Євгенія",
    "Щегольський Артур",
    "Музика Наталія",
    "Соколовська Ірина",
    "Мінчева Ірина",
    "Гурин Ольга",
    "Волощук Мария",
    "Яворська Олександра",
    "Завальницька Ірина"
]

DEFAULT_JOURNAL = [
    {
        "Дата": "2026-10-14",
        "Спеціальність": "8.6 Дослідження НЗПРАП; 8.15 дослідження СОР",
        "Метод": "Газова хромато-мас-спектрометрія (Gas chromatography with mass spectrometry)",
        "Категорія СЗ / об'єкта": "Сертифікований / первинний СЗ (атестоване значення, паспорт/сертифікат, термін придатності)",
        "№ провадження": "19/115/8.6/1234",
        "Об'єкт / СЗ": "СЗ амфетаміну (паспорт № 45/26, термін придатності чинний)",
        "Виконавець": "Музика Наталія",
        "Результат": "Tr ± 0.05 хв, Match > 900, дрейф відсутній, критерії дотримано",
        "Статус": "Відповідає",
        "Де фіксується": "Висновок експерта № 1234, Робочий журнал ВЛКЯ, АСУДЕУ"
    }
]


def load_journal():
    """Завантажує журнал із CSV-файлу, якщо він існує, або повертає початкові дані."""
    if os.path.exists(JOURNAL_FILE):
        try:
            df_loaded = pd.read_csv(JOURNAL_FILE, dtype=str).fillna("")
            if not df_loaded.empty:
                return df_loaded.to_dict(orient="records")
        except Exception as e:
            st.warning(f"Не вдалося прочитати {JOURNAL_FILE}: {e}")
    return [dict(row) for row in DEFAULT_JOURNAL]


def save_journal(records):
    """Зберігає поточний список записів журналу у CSV-файл."""
    try:
        df_to_save = pd.DataFrame(records)
        df_to_save.to_csv(JOURNAL_FILE, index=False, encoding="utf-8-sig")
    except Exception as e:
        st.error(f"Помилка збереження файлу {JOURNAL_FILE}: {e}")


menu = st.sidebar.radio(
    "Навігація",
    ["📋 Журнал ВЛКЯ", "📝 Текст до Висновку експерта", "⚠️ Доповідна записка (Відхилення)"]
)

if "journal" not in st.session_state:
    st.session_state.journal = load_journal()
    if not os.path.exists(JOURNAL_FILE):
        save_journal(st.session_state.journal)

if menu == "📋 Журнал ВЛКЯ":
    st.subheader("Журнал обліку внутрішньолабораторного контролю якості")
    st.caption(f"Файл автозбереження: `{JOURNAL_FILE}`")

    # Форма додавання запису
    with st.expander("➕ Додати новий запис ВЛКЯ"):
        with st.form("add_form"):
            col1, col2 = st.columns(2)
            with col1:
                date_val = st.date_input("Дата", datetime.now(), help="Оберіть дату проведення контролю ВЛКЯ")
                spec_val = st.selectbox("Спеціальність", SPECIALTIES, help="Оберіть напрямок досліджень за сферою акредитації")
                method_val = st.selectbox(
                    "Метод",
                    METHODS,
                    index=0,
                    help="Оберіть метод випробувань"
                )
                ref_cat_val = st.selectbox(
                    "Категорія СЗ / об'єкта контролю",
                    REFERENCE_CATEGORIES,
                    help="Оберіть статус стандартного зразка, контрольної проби або обладнання"
                )
                case_val = st.text_input(
                    "№ провадження",
                    value="",
                    placeholder="Наприклад: 19/115/8.6/1401 (або Плановий контроль / Серія № 12 / Б/Н)",
                    help="Не обов'язково прив'язувати до конкретної справи: можна вказати 'Плановий контроль', серію або залишити порожнім"
                )
                exec_val = st.selectbox(
                    "Виконавець",
                    EXPERTS,
                    index=EXPERTS.index("Музика Наталія") if "Музика Наталія" in EXPERTS else 0,
                    help="Експерт, який проводив вимірювання чи аналіз"
                )
            with col2:
                obj_val = st.text_input(
                    "Об'єкт / Стандартний зразок",
                    value="",
                    placeholder="Наприклад: СЗ амфетаміну № 45/26 (термін дії до ___), ІЧ-спектрометр №2",
                    help="Вкажіть назву, паспорт/сертифікат, термін придатності СЗ або ідентифікатор обладнання"
                )
                res_val = st.text_area(
                    "Результат перевірки",
                    value="",
                    placeholder="Наприклад: Tr ± 0.05 хв, Match > 900, дрейф відсутній; або: стабільність і збіг спектрів у межах критеріїв",
                    help="Зазначте фактичні значення, відсутність дрейфу/деградації та відповідність критеріям прийнятності"
                )
                status_val = st.selectbox("Статус", ["Відповідає", "Не відповідає"], help="Оцінка відповідності результату")
                loc_val = st.text_input(
                    "Де фіксується",
                    value="Висновок експерта, Робочий журнал ВЛКЯ, АСУДЕУ",
                    placeholder="Висновок експерта / Робочий журнал ВЛКЯ / Журнал перевірки СЗ / АСУДЕУ",
                    help="Документ або журнал, де зафіксовано первинні дані та простежуваність"
                )

            submitted = st.form_submit_button("Зберегти запис")
            if submitted:
                st.session_state.journal.insert(0, {
                    "Дата": str(date_val),
                    "Спеціальність": spec_val,
                    "Метод": method_val,
                    "Категорія СЗ / об'єкта": ref_cat_val,
                    "№ провадження": case_val.strip() if case_val.strip() else "Плановий контроль (Б/Н)",
                    "Об'єкт / СЗ": obj_val.strip() if obj_val.strip() else "Не вказано",
                    "Виконавець": exec_val,
                    "Результат": res_val.strip() if res_val.strip() else "Параметри відповідають критеріям",
                    "Статус": status_val,
                    "Де фіксується": loc_val.strip() if loc_val.strip() else "Робочий журнал ВЛКЯ, АСУДЕУ"
                })
                save_journal(st.session_state.journal)
                st.success("Запис успішно додано та збережено у файл!")

    # Блок видалення запису
    with st.expander("🗑️ Видалити запис з журналу"):
        if st.session_state.journal:
            # Створюємо список рядків для вибору запису на видалення
            options_to_delete = [
                f"Індекс {i} | {item.get('Дата', '')} | {item.get('№ провадження', '')} | {item.get('Об\'єкт / СЗ', '')}"
                for i, item in enumerate(st.session_state.journal)
            ]
            selected_to_delete = st.selectbox("Оберіть запис для видалення:", options_to_delete)
            pin_input = st.text_input("Введіть пароль підтвердження видалення:", type="password", key="delete_pin")
            
            if st.button("🗑️ Підтвердити видалення обраного запису"):
                if pin_input == "1982":
                    index_to_del = int(selected_to_delete.split(" | ")[0].replace("Індекс ", ""))
                    deleted_item = st.session_state.journal.pop(index_to_del)
                    save_journal(st.session_state.journal)
                    st.success(f"Запис '{deleted_item.get('№ провадження', '')}' успішно видалено та оновлено файл!")
                    st.rerun()
                else:
                    st.error("❌ Невірний пароль! Видалення скасовано.")
        else:
            st.info("Журнал порожній, немає записів для видалення.")

    df = pd.DataFrame(st.session_state.journal)

    # Фільтри журналу для швидкого пошуку та звітності
    f_col1, f_col2, f_col3 = st.columns(3)
    with f_col1:
        filter_spec = st.selectbox("Фільтр за спеціальністю", ["Усі"] + SPECIALTIES)
    with f_col2:
        filter_status = st.selectbox("Фільтр за статусом", ["Усі", "Відповідає", "Не відповідає"])
    with f_col3:
        filter_query = st.text_input("Пошук за текстом (СЗ, справа, виконавець)", placeholder="Введіть ключове слово...")

    filtered_df = df.copy()
    if filter_spec != "Усі" and "Спеціальність" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["Спеціальність"] == filter_spec]
    if filter_status != "Усі" and "Статус" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["Статус"] == filter_status]
    if filter_query.strip():
        q = filter_query.strip().lower()
        filtered_df = filtered_df[
            filtered_df.apply(lambda r: any(q in str(val).lower() for val in r.values), axis=1)
        ]

    # Короткі показники
    m1, m2, m3 = st.columns(3)
    m1.metric("Усього записів", len(df))
    m2.metric("Відповідає", int((df["Статус"] == "Відповідає").sum()) if "Статус" in df.columns else 0)
    m3.metric("Не відповідає", int((df["Статус"] == "Не відповідає").sum()) if "Статус" in df.columns else 0)

    st.dataframe(filtered_df, use_container_width=True)

    csv = filtered_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button("📥 Експорт журналу в CSV", csv, "journal_vlkya.csv", "text/csv")

elif menu == "📝 Текст до Висновку експерта":
    st.subheader("Генератор фрагменту тексту ВЛКЯ для Висновку експерта")
    template_mode = st.radio(
        "Оберіть шаблон формулювання",
        [
            "Стандартний контроль із прив'язкою до провадження",
            "Контроль із зазначенням простежуваності СЗ, стабільності та критеріїв"
        ],
        horizontal=True
    )

    c1, c2 = st.columns(2)
    with c1:
        c_num = st.text_input("№ провадження", "19/115/8.6/1234", placeholder="Наприклад: 19/115/8.6/1234 або серія")
        spec = st.text_input("Спеціальність", "8.6", placeholder="Наприклад: 8.6")
        meth = st.text_input("Метод", "ГХ-МС", placeholder="Наприклад: ГХ-МС, ІЧ-Фурьє спектрометрія")
        sample = st.text_input("Назва / статус СЗ", "стандартного зразка амфетаміну (паспорт № 45/26, термін придатності чинний)")
    with c2:
        criteria_t = st.text_input(
            "Критерії прийнятності / стабільність",
            "відтворюваність часу утримання, збіг спектральних характеристик, відсутність дрейфу та у межах допустимої невизначеності"
        )
        res_t = st.text_area(
            "Результат",
            "Отримані параметри відповідають паспортним даним та встановленим критеріям у межах допустимої невизначеності."
        )

    if template_mode == "Стандартний контроль із прив'язкою до провадження":
        snippet = f"""ВНУТРІШНІЙ КОНТРОЛЬ ЯКОСТІ (ВЛКЯ):
Відповідно до Плану заходів із організації забезпечення достовірності результатів досліджень (ДСТУ ISO/IEC 17025) за спеціальністю {spec}, паралельно з дослідженням об'єктів експертного провадження № {c_num} виконано аналіз {sample} методом {meth}.
Результат контролю: {res_t}"""
    else:
        snippet = f"""ВНУТРІШНІЙ КОНТРОЛЬ ЯКОСТІ (ВЛКЯ) ТА ПРОСТЕЖУВАНІСТЬ:
Відповідно до вимог ДСТУ ISO/IEC 17025 за спеціальністю {spec} (провадження № {c_num}) проведено контрольний аналіз {sample} методом {meth} із перевіркою параметрів ({criteria_t}).
Стабільність аналітичної системи та придатність стандартного зразка підтверджено. Результат контролю: {res_t}"""

    st.code(snippet, language="markdown")
    st.download_button("💾 Завантажити TXT", snippet, "snippet_vlkya.txt")

elif menu == "⚠️ Доповідна записка (Відхилення)":
    st.subheader("Оформлення доповідної записки при виявленні відхилення")
    d_date = st.date_input("Дата відхилення", datetime.now())
    d_cases = st.text_input("Зачеплені провадження", "19/115/8.6/1350 - 1353")
    d_dev = st.text_area("Опис відхилення", "Зсув часу утримання Tr на 0.25 хв")

    selected_actions = st.multiselect(
        "Оберіть типові коригувальні дії зі списку",
        options=STANDARD_ACTIONS,
        default=[
            "Призупинено дослідження серії експертних проваджень до з’ясування причин та усунення відхилення",
            "Проведено технічне обслуговування (ТО) газової лінії та перевірено тиск/потоки газів",
            "Виконано заміну септи інжектора",
            "Виконано обрізку або заміну хроматографічної колонки",
            "Проведено повторне калібрування приладу / побудову калібрувальної залежності",
            "Виконано тест autotune та перевірено вакуум / герметичність газових з’єднань і фітингів"
        ]
    )
    use_custom = st.checkbox("Додати власні коригувальні дії вручну", value=True)
    custom_actions_text = ""
    if use_custom:
        custom_actions_text = st.text_area(
            "Додаткові коригувальні дії (кожна з нового рядка)",
            "При повторному запуску СЗ параметри повністю відновлено та відповідають критеріям методики."
        )

    combined_list = list(selected_actions)
    if use_custom and custom_actions_text.strip():
        for line in custom_actions_text.splitlines():
            if line.strip():
                combined_list.append(line.strip())

    formatted_actions = "\n".join([f"{i + 1}. {act}" for i, act in enumerate(combined_list)]) or "Коригувальні дії не вказано."

    memo = f"""Завідувачу відділу ДМРВ
Миколаївського НДЕКЦ МВС
Олександру ЗАНОХІ

ДОПОВІДНА ЗАПИСКА
про результати внутрішньолабораторного контролю якості та усунення відхилення

Дата: {d_date}
Провадження: {d_cases}

Виявлено відхилення: {d_dev}

Вжиті коригувальні дії:
{formatted_actions}
"""
    st.text_area("Готова доповідна записка", memo, height=300)
    st.download_button("📥 Завантажити доповідну TXT", memo, "dopovidna.txt")
