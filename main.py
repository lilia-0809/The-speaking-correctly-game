import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import speech_recognition as sr
from googletrans import Translator
import random

words_by_level = {
    "easy": ["кот", "собака", "яблоко", "молоко", "солнце"],
    "medium": ["банан", "школа", "друг", "окно", "жёлтый"],
    "hard": ["технология", "университет", "информация", "произношение", "воображение"]
}

DURATION = 5  # секунды записи
SAMPLE_RATE = 44100


def record_audio(filename="temp_recording.wav"):
    """Записывает голос пользователя и сохраняет в файл"""
    print("🎤 Запись начнётся через 1 секунду... Говори перевод!")
    sd.sleep(1000)  # пауза 1 секунда перед записью
    
    recording = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16"
    )
    sd.wait()
    
    wav.write(filename, SAMPLE_RATE, recording)
    print("✅ Запись завершена!")


def recognize_speech(filename="temp_recording.wav"):
    """Распознаёт речь из аудиофайла"""
    recognizer = sr.Recognizer()
    
    try:
        with sr.AudioFile(filename) as source:
            audio = recognizer.record(source)
        
        text = recognizer.recognize_google(audio, language="en-US")
        return text.lower().strip()
    
    except sr.UnknownValueError:
        return None
    except sr.RequestError:
        return None


def get_correct_translation(word):
    """Получает правильный перевод слова через Google Translate"""
    translator = Translator()
    try:
        result = translator.translate(word, src='ru', dest='en')
        return result.text.lower().strip()
    except Exception:
        return backup_translations.get(word, "")


def check_answer(spoken_text, correct_translation):
    """Проверяет, совпадает ли произнесённый текст с правильным переводом"""
    if not spoken_text:
        return False
    
    spoken_clean = spoken_text.lower().strip().rstrip(".")
    correct_clean = correct_translation.lower().strip()
    
    return spoken_clean == correct_clean


def select_level():
    """Позволяет игроку выбрать уровень сложности"""
    print("      ВЫБЕРИТЕ УРОВЕНЬ СЛОЖНОСТИ")
    print("  1. Легкий   (простые слова)")
    print("  2. Средний  (средние слова)")
    print("  3. Сложный  (сложные слова)")
    print("†" * 40)

    while True:
        choice = input("Введите номер уровня (1-3): ").strip()
        print("†" * 40)
        
        if choice == "1":
            return "easy"
        elif choice == "2":
            return "medium"
        elif choice == "3":
            return "hard"
        else:
            print("Неверный ввод. Введите 1, 2 или 3.")

def play_round(word, correct_translation):
    """Проводит один раунд игры"""
    print(f"\n📌 Слово на русском: {word.upper()}")
    print("Нажмите Enter и произнесите перевод на английском...")
    input()

    record_audio()
    recognized = recognize_speech()

    recognized = recognized.lower() if recognized else None
    
    if recognized is None:
        print("❌ Не удалось распознать речь. Попробуйте говорить чётче.")
        return False
    
    print(f"🎤 Вы сказали: '{recognized}'")
    print(f"✓ Правильный перевод: '{correct_translation}'")

    if check_answer(recognized, correct_translation):
        print("🎉 ПРАВИЛЬНО! Отличная работа!")
        return True
    else:
        print("❌ НЕВЕРНО. Попробуйте в следующий раз!")
        return False


def play_game():
    """Главная функция игры"""
    print("⨝" * 50)
    print("                  ЗДРАВСТВУЙ🖐️")
    print("           ИГРА-“Говори правильно”")
    print("Правила:")
    print("• Вам показывается слово на русском языке")
    print("• Вы должны произнести его перевод на английском")
    print("• Программа распознаёт вашу речь и проверяет ответ")
    print("†" * 50)

    level = select_level()
    available_words = words_by_level[level].copy()

    translations = {}
    print("\n⏳ Загружаем переводы...")
    for word in available_words:
        translations[word] = get_correct_translation(word)

    score = 0
    total = len(available_words)
    
    print(f"\n🎮 НАЧИНАЕМ! Всего слов: {total}")
    
    for i in range(1, total + 1):
        word = random.choice(available_words)
        available_words.remove(word)  # Удаляем, чтобы не повторялось
        translation = translations[word]
        
        print(f"\n--- Раунд {i} из {total} ---")
        
        if play_round(word, translation):
            score += 1

    print("\n" + "†" * 50)
    print("              ИТОГИ ИГРЫ")
    print(f"Правильных ответов: {score} из {total}")
    percentage = (score / total) * 100
    print(f"Процент успеха: {percentage:.0f}%")
    
    if percentage == 100:
        print("🏆 ИДЕАЛЬНО! Вы мастер перевода!")
    elif percentage >= 70:
        print("👍 ХОРОШО! Так держать!")
    elif percentage >= 40:
        print("💪 Неплохо! Есть к чему стремиться.")
    else:
        print("📚 Требуется больше практики!")
    
    print("⨝" * 50)

    again = input("\nХотите сыграть ещё? (да/нет): ").strip().lower()
    if again in ["да", "yes", "y", "д"]:
        play_game()
    else:
        print("Спасибо за игру! До встречи! 👋")

if __name__ == "__main__":
    try:
        play_game()
    except KeyboardInterrupt:
        print("\n\nИгра прервана. До свидания!")
    except Exception as e:
        print(f"\n⚠️ Произошла ошибка: {e}")