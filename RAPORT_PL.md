# CineScope • Test rekomendacji, 17.12.2026

## Porównanie V8 i V8.1

W lokalnym teście na Windows sprawdzono 261 tytułów z katalogu liczącego 9 758 pozycji. Dla każdego z nich utworzono profil z jedną oceną 5/5. Trafienie oznaczało obecność innego filmu z tej samej kolekcji TMDB w pierwszej dziesiątce.

| Miara | V8 | V8.1 |
|---|---:|---:|
| Trafienia | 239/261 | 253/261 |
| Hit Rate@10 | 91,57% | 96,93% |
| MRR@10 | 0,7676 | 0,8928 |
| Mediana czasu obliczeń | 246,14 ms | 55,31 ms |

Liczba trafień wzrosła o 14, a mediana czasu obliczeń spadła o 77,53%. Wyniki dotyczą wyszukiwania filmów z tej samej kolekcji. Ocena osobistych preferencji widzów wymaga odrębnego badania.

[Metoda i ograniczenia](RAPORT_PL.md) · [Dane V8](benchmark/results/v8.csv) · [Dane V8.1](benchmark/results/new.csv)

Zestaw startowy 250 filmów nie wystarcza do odtworzenia wyników. Do powtórzenia testu potrzebny jest rozszerzony katalog z identyfikatorami kolekcji.

## Metoda

Skrypt evaluate.py kopiuje do tymczasowej bazy jedynie tabele movies i movie_genres. Wybiera filmy z dodatnim collection_id, dla których istnieje co najmniej jeden inny film z tym samym identyfikatorem kolekcji. Każdy tytuł jest sprawdzany oddzielnie. Identyfikator kolekcji nie wchodzi do rankingu.

Hit Rate@10 to odsetek prób z trafieniem. MRR@10 to średnia odwrotność pozycji pierwszego trafienia. Pozycja druga daje 0,5, a brak trafienia w pierwszej dziesiątce daje 0. Kolumna first_hit_or_zero zawiera tę pozycję lub 0. Czas obejmuje wywołanie funkcji rankingu wraz z odczytem danych, bez renderowania strony. Mediana uwzględnia ponowne wykorzystanie macierzy w pamięci. Wyniki nie opisują czasu pierwszego uruchomienia.

## Co się zmieniło


V8 wstępnie wybierała do 3 000 kandydatów i powtarzała gatunki w jednym dokumencie TF-IDF. V8.1 oblicza osobne podobieństwa cosinusowe dla opisu (35%), tytułu (32%), gatunków (23%) i reżysera (10%). Wagi ustalono ręcznie. Wynik jest średnią ważonych podobieństw do maksymalnie 100 pozycji ocenionych na 4 lub 5 albo dodanych do ulubionych. Gdy profil zawiera więcej pozycji, wybierane są najniższe identyfikatory. Do obliczeń trafia maksymalnie 20 000 pozycji z pierwszeństwem dla tytułów profilowych i popularnych. Cały badany katalog zmieścił się w tym limicie.


## Interpretacja

Wynik Hit Rate@10 wzrósł o 5,36 punktu procentowego. Filmy z jednego cyklu często mają podobne tytuły. Eksperyment może więc faworyzować zwiększenie wpływu tytułu na ranking. Zmieniono też sposób doboru kandydatów, co utrudnia określenie wpływu każdego czynnika oddzielnie. Wpływ rekomendacji na zadowolenie widza można zbadać oddzielnie za pomocą study.py.

We wcześniejszym teście w środowisku Linux z inną kopią katalogu zakwalifikowano 260 filmów. Wyników obu sesji nie połączono. Dołączone pliki CSV dotyczą wyłącznie lokalnego testu Windows.
