# Raport postępu projektu dyplomowego — 17.12.2026

**Temat:** Projekt i implementacja aplikacji webowej do rekomendacji filmów z wykorzystaniem Content-Based Filtering  
**Autor:** Vladyslav Hrytsai  
**Kierunek:** Informatyka

## Cel projektu
Celem jest stworzenie aplikacji webowej, która umożliwia wyszukiwanie i ocenianie filmów, seriali, animacji i anime oraz generowanie rekomendacji na podstawie preferencji użytkownika. System korzysta z Pythona, Flask, SQLite, scikit-learn oraz API TMDB.

## Harmonogram prac od marca do grudnia

Poniższy harmonogram jest odtworzony na podstawie dotychczasowych etapów projektu. W miesiącach bez potwierdzonej daty należy dostosować opis do faktycznego przebiegu prac.

| Miesiąc | Zakres prac |
|---|---|
| Marzec | Poszukiwanie i wybór tematu pracy. Analiza różnych pomysłów, ostatecznie wybór systemu rekomendacji filmów. |
| Kwiecień | Analiza wymagań, określenie funkcji aplikacji i przygotowanie architektury systemu. |
| Maj | Etap przygotowawczy: wybór technologii, zaplanowanie struktury bazy danych i sposobu generowania rekomendacji (datę należy potwierdzić). |
| Czerwiec | Implementacja pierwszej wersji aplikacji Flask: katalog 250 filmów, wyszukiwanie, oceny, ulubione, konta użytkowników, integracja TMDB i algorytm Content-Based Filtering. Utworzenie repozytorium GitHub, prace nad asystentem Gemini i interfejsem. |
| Lipiec | Brak jednoznacznie udokumentowanego etapu; do uzupełnienia zgodnie z rzeczywistymi pracami. |
| Sierpień | Brak jednoznacznie udokumentowanego etapu; do uzupełnienia zgodnie z rzeczywistymi pracami. |
| Wrzesień | Ponowne uruchomienie projektu, przegląd istniejących funkcji i określenie kolejnych kierunków rozbudowy katalogu, profilu i interfejsu. |
| Październik | Prace nad projektem w tym miesiącu wymagają potwierdzenia; plan dalszej rozbudowy i dopracowania aplikacji. |
| Listopad | Przygotowanie szczegółowej listy zadań, określenie priorytetów i planu rozwoju: baza danych, konta użytkowników, oceny i ulubione. |
| Grudzień (do 17.12) | Przygotowanie rozszerzonego kodu importu TMDB oraz podziału katalogu na filmy, seriale, animacje i anime. Dodanie filtrów gatunku i roku, sortowania, angielskiego interfejsu z wyborem polskiego i niemieckiego oraz ustawień wyglądu. Testy automatyczne i migracja kopii istniejącej bazy danych. Pełny import z TMDB pozostaje do uruchomienia z własnym kluczem. |

## Status projektu na dziś

**Zrealizowane wcześniej:** podstawowa aplikacja webowa, baza 250 filmów, system logowania, oceny, ulubione, profil, rekomendacje oparte na zawartości i integracja TMDB.

**Przygotowane w aktualizacji:** rozszerzenie struktury bazy na różne typy treści; skrypt masowego importu, kategorie, filtry gatunków i lat, wyszukiwanie pełnotekstowe, trzy języki interfejsu i ustawienia wyglądu. Weryfikacja migracji kopii bazy nie wykazała utraty kont, ocen ani ulubionych.

**W trakcie / do wykonania:** uruchomienie nowego importu TMDB na moim komputerze, sprawdzenie plakatów, opisów, zwiastunów i poprawności kategorii, porównanie jakości rekomendacji, testy wydajności i przygotowanie dokumentacji końcowej. Integracja Gemini wymaga aktywnego klucza i dostępnego limitu.

## Plan do obrony — styczeń 2027

1. Uruchomienie rozszerzonej wersji aplikacji i importu danych.
2. Testy katalogu, filtrowania, profilu i rekomendacji na rzeczywistych danych.
3. Poprawienie wykrytych błędów oraz optymalizacja zapytań i algorytmu.
4. Uzupełnienie dokumentacji: opis architektury, bazy danych, algorytmu, interfejsu, testów i źródeł.
5. Przygotowanie prezentacji końcowej, scenariusza demonstracji i odpowiedzi na pytania promotora.

## Krótkie wystąpienie dla promotora

Od marca pracuję nad aplikacją webową do rekomendacji filmów. Na początku wybrałem temat, przeanalizowałem wymagania i zaplanowałem architekturę systemu. Następnie przygotowałem pierwszą wersję aplikacji w Pythonie i Flasku z bazą SQLite oraz algorytmem Content-Based Filtering.

Obecnie rozwijam katalog, który początkowo zawierał 250 filmów. Przygotowałem mechanizm importu większej liczby filmów, seriali, animacji i anime z TMDB, podział na kategorie, wyszukiwanie oraz filtrowanie według gatunku i roku. W nowej wersji dodałem też angielski interfejs, możliwość zmiany języka oraz ustawienia wyglądu.

Do obrony chcę uruchomić import na rzeczywistych danych, sprawdzić poprawność rekomendacji, przetestować działanie aplikacji i ukończyć dokumentację projektu.


## Rozszerzenie funkcjonalności – aktualizacja kodu

Przygotowano sortowanie według daty dodania do katalogu (nie według daty premiery), ukraińską wersję interfejsu oraz dwa moduły rozmów. Pierwszy pozwala rozmawiać z Gemini o konkretnym filmie, w osobnych trybach ze spoilerami i bez nich. Drugi to pokój dyskusyjny przypisany do filmu, w którym zalogowani użytkownicy mogą rozmawiać, oznaczać spoilery, usuwać swoje wiadomości i zgłaszać cudze. Pokój działa między kontami korzystającymi z tej samej instancji aplikacji. Wyszukiwanie na podstawie opisu uruchamia najpierw Gemini i dopasowuje jego odpowiedź do lokalnej bazy; gdy usługa jest niedostępna, korzysta z wyszukiwania lokalnego.

Testy automatyczne przeszły pomyślnie, w tym test komunikacji pomiędzy dwoma kontami i prywatności historii AI. Do wykonania pozostaje weryfikacja rzeczywistych wywołań Gemini, test na komputerze użytkownika oraz ewentualne wdrożenie publiczne z moderacją. Raport odnotowuje przygotowanie kodu, a nie potwierdzenie pełnego importu czy wdrożenia.
