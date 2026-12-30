# Zasady dla Claude

Odpowiadaj właścicielowi po polsku. To zaszyfrowana strona z badaniami genealogicznymi, publikowana przez GitHub Pages z gałęzi `main`.

## Stała zasada właściciela
Gdy w rozmowie ustalisz coś nowego o rodzinie, od razu zaktualizuj stronę **i** podsumowanie .md, bez osobnego pytania. Każdy wpis musi mieć wycinek metryki i link do skanu (Skanoteka).

## Prywatność
- Repozytorium jest publiczne. Nie zapisuj w nim jawnie nazwisk, ustaleń, loginu ani hasła, także w opisach commitów.
- O login i hasło zapytaj właściciela, jeśli nie padły w rozmowie. Podawaj je tylko przez zmienne środowiskowe.
- Nie dodawaj dat, miejsc ani nazwisk rodowych osób żyjących, dopóki właściciel wyraźnie o to nie poprosi.

## Tania aktualizacja (nie czytaj baza.html, ma 10 MB)
    pip install cryptography markdown pillow
    export DRZEWO_LOGIN=... DRZEWO_HASLO=...
    python3 narzedzia/strona.py rozpakuj                      # raz na sesję
    python3 narzedzia/strona.py wytnij zrzut.jpg nazwa.jpg x1 y1 x2 y2
    python3 narzedzia/strona.py wpis nowy.json                # poza repozytorium
    python3 narzedzia/strona.py wyslij "Aktualizacja"

Wpis: `{"data":"29.12.2026","tytul":"","rodzina":"klucz z praca/rodziny.json","status":"M|I|R|P|T","tekst":"markdown","osoby":{"id":"Imię"},"skany":[{"plik":"nazwa.jpg","podpis":"","url":"https://metryki..."}]}`.
Pole `rodzina` wybiera zakładkę. Wpis sam trafia na górę tej zakładki, na listę „Ostatnio odkryte” i do pliku .md.

Inne pliki w `praca/` (edytuj tylko potrzebny fragment, szukaj grepem):
- `osoby.json`: zmiany kart, np. `{"piotr":{"l":"nowe daty","+e":[["data","zdarzenie","link"]]}}`; `+e`, `+f`, `+k` dopisują.
- `latki.json`: pary `["stary tekst","nowy tekst"]` dla reszty strony; stary tekst musi wystąpić raz.
- `rodzina.json`: osoby na wykresach, jedna linia na osobę (`n` imię, `d` daty, `p` m/k, `f` ojciec, `m` matka, `s` P gdy niepewne, `z` 1 gdy rodzice tylko z indeksu, `o` id karty, `r` rodzina, czyli kolor).
- `zakladki.html`: strony rodzin i zakładka połączeń. Nową osobę dopisz też do wiersza pokolenia w stałych `KAL`, `SW`, `SP`, `V` (małżeństwa oddziela przecinek); linie i położenie liczą się same.
- `cele.md`: zakładka Cele, `- [ ]` do zrobienia, `- [x]` zrobione. Po każdej pracy odhacz i dopisz nowe; trafia też do pliku .md.
- Status wpisu `Z` oznacza źródło inne niż metryka (strona, książka); obrazem jest wtedy krótki wycinek tej strony.
- `raport.md`: popraw miejsca, które nowe ustalenie unieważnia.
- Zdjęcie rodzinne bez adresu w sieci: `"url":"rodzina"`. Wykadruj z niego osoby, które mogą żyć.
