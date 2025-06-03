[![Open in Codespaces](https://classroom.github.com/assets/launch-codespace-2972f46106e565e64193e422d61a12cf1da4916b45550586e14ef0a7c637dd04.svg)](https://classroom.github.com/open-in-codespaces?assignment_repo_id=18780601)

# Równoległe przetwarzanie obrazów rastrowych - Dokumentacja

## Etap I

### 1. Wstępny opis działania programu
  Aplikacja do równoległego przetwarzania obrazów rastrowych. Aplikacja zakłada implementację kilku podstawowych operacji na obrazie i możliwość łatwego rozbudowania o kolejne. Przetwarzanie obrazów realizowane będzie za pomocą framework’u OpenCL, a także biblioteki OpenCV. Planowana jest implementacja wykrywania tekstu na wgrywanych obrazach za pomocą OCR. 

### 2. Analiza MoSCoW

#### MUST (Musi mieć):
- Przetwarzanie równoległe
- Wczytywanie obrazów
- Przetwarzanie obrazów
- Wybór filtrów wraz z parametrami
- Zapis przetworzonego obrazu do pliku
- Obsługa różnych formatów plików obrazów

#### SHOULD (Powinno mieć):
- Automatycznie generowany podgląd przetworzonego obrazu z wybranymi filtrami
- Historia operacji (możliwość cofania zmian)

#### COULD (Może mieć):
- Implementacja OCR do wykrywania tekstu widocznego na obrazach
- Zapis oraz wczytywanie ustawień filtrów do/z pliku

#### WONT (Nie będzie mieć):
- Wykrywanie obiektów widocznych na obrazie
- Generowanie przykładowych obrazów przy użyciu LLM

### 3. Diagram przypadków użycia

```mermaid
graph LR
  actor1{👤Użytkownik}
  actor2{👤Administrator}
  case01((Wczytaj obraz))
  case02((Przetwórz obraz))
  case03((Zapisz obraz))
  case04((Wykryj tekst z obrazu za pomocą OCR))
  case05((Zapisz ustawienia filtrów do pliku))
  case06((Wczytaj ustawienia filtrów z pliku))
  case11((Wybierz plik z obrazem))
  case12((Wyświetl wygenerowany podgląd obrazu))
  case13((Wybierz filtry))
  case14((Wybierz ścieżkę zapisu obrazu))
  case15((Ogranicz obszar wykrywania tekstu))
  case16((Wyświetl wykryty tekst))
  case17((Wybierz ścieżkę zapisu pliku ustawień))
  case18((Wybierz plik z ustawieniami))
  case21((Cofnij wybór filtru))
  case22((Wybierz parametry filtrów))
  actor1 --- case01
  actor1 --- case02
  actor1 --- case03
  actor1 --- case04
  actor1 --- case05
  actor1 --- case06
  case01 <-.->|&lt;&lt;Extend&gt;&gt;| case11
  case01 -.->|&lt;&lt;Include&gt;&gt;| case12
  case02 -.->|&lt;&lt;Include&gt;&gt;| case12
  case02 <-.->|&lt;&lt;Extend&gt;&gt;| case13
  case03 -.->|&lt;&lt;Include&gt;&gt;| case14
  case04 <-.->|&lt;&lt;Extend&gt;&gt;| case15
  case04 -.->|&lt;&lt;Include&gt;&gt;| case16
  case05 <-.->|&lt;&lt;Extend&gt;&gt;| case17
  case06 <-.->|&lt;&lt;Extend&gt;&gt;| case18
  case13 <-.->|&lt;&lt;Extend&gt;&gt;| case21
  case13 -.->|&lt;&lt;Include&gt;&gt;| case22
  subgraph Równoległe_przetwarzanie_obrazów_rastrowych
  case01; case02; case03; case04; case05; case06; case11; case12; case13; case14; case15; case16; case17; case18; case21; case22
  end
  actor2 -.-> Równoległe_przetwarzanie_obrazów_rastrowych
```

#### Opis przypadków użycia

##### Przypadek użycia: Przetwórz obraz
Ścieżka podstawowa

| Aktor Główny | Krok | Akcja                                                                    |
| ------------ | ---- | ------------------------------------------------------------------------ |
| System       | 1    | Wyświetla interfejs aplikacji                                            |
| Użytkownik   | 2    | Wybiera opcję wgrywania obrazu                                           |
| System       | 3    | Wyświetla okno wyboru pliku                                              |
| Użytkownik   | 4    | Wybiera prawidłowy plik obrazu                                           |
| System       | 5    | Weryfikuje czy wgrany plik jest obrazem                                  |
| System       | 6    | Wyświetla podgląd wgranego obrazu                                        |
| Użytkownik   | 7    | Wybiera pożądany filtr                                                   |
| System       | 8    | Wyświetla zaktualizowany podgląd obrazu z użytym filtrem                 |
| System       | 9    | Wyświetla dostępne parametry filtru                                      |
| Użytkownik   | 10   | Ustawia parametry filtru z prawidłowego zakresu                          |
| System       | 11   | Weryfikuje poprawność wprowadzonych parametrów                           |
| System       | 12   | Wyświetla zaktualizowany pogląd obrazu ze zmienionymi parametrami filtru |

Ścieżka alternatywna

| Aktor Główny | Krok  | Akcja                                                                                | Powrót |
| ------------ | ----- |------------------------------------------------------------------------------------- | ------ |
| Użytkownik   | 4a_1  | Wybiera plik niebędący obrazem                                                       |        |
| System       | 4a_2  | Wyświetla informacje o konieczności wyboru pliku o odpowiednim rozszerzeniu          |   3    |
| Użytkownik   | 10a_1 | Wybiera parametry spoza dostępnego zakresu                                           |        |
| System       | 10a_2 | Ustawia wartość maksymalną/minimalną parametru w zależności od wprowadzonych danych  |   11   |

***

##### Przypadek użycia: Wczytaj ustawienia filtrów z pliku
Ścieżka podstawowa

| Aktor Główny | Krok | Akcja                                                                         |
| ------------ | ---- | ----------------------------------------------------------------------------- |
| System       | 1    | Wyświetla interfejs aplikacji                                                 |
| Użytkownik   | 2    | Wybiera opcję wgrywania obrazu                                                |
| System       | 3    | Wyświetla okno wyboru pliku                                                   |
| Użytkownik   | 4    | Wybiera prawidłowy plik obrazu                                                |
| System       | 5    | Weryfikuje czy wgrany plik jest obrazem                                       |
| System       | 6    | Wyświetla podgląd wgranego obrazu                                             |
| Użytkownik   | 7    | Wybiera opcję wgrywania ustawień filtrów z pliku                              |
| System       | 8    | Wyświetla okno wyboru pliku ustawień filtrów                                  |
| Użytkownik   | 9    | Wybiera prawidłowy plik ustawień filtrów                                      |
| System       | 10   | Weryfikuje czy wgrany plik zawiera ustawienia filtrów                         |
| System       | 11   | Weryfikuje czy parametry filtrów z wgranego pliku są w prawidłowym zakresie   |
| System       | 12   | Wprowadza ustawienia filtrów z pliku do aplikacji                             |
| System       | 13   | Wyświetla zaktualizowany podgląd obrazu ze zastosowanymi ustawieniami filtrów |

Ścieżka alternatywna

| Aktor Główny | Krok  | Akcja                                                                                          | Powrót |
| ------------ | ----- |----------------------------------------------------------------------------------------------- | ------ |
| Użytkownik   | 4a_1  | Wybiera plik niebędący obrazem                                                                 |        |
| System       | 4a_2  | Wyświetla informacje o konieczności wyboru pliku o odpowiednim rozszerzeniu                    |   3    |
| Użytkownik   | 9a_1  | Wybiera plik niezawierający ustawień filtrów                                                   |        |
| System       | 9a_2  | Wyświetla informacje o konieczności wyboru pliku zawierającego odpowiednie ustawienia filtrów  |   8    |
| Użytkownik   | 9b_1  | Wybiera plik zawierający nieprawidłowe filtry                                                  |        |
| System       | 9b_2  | Wyświetla informacje o konieczności wyboru pliku zawierającego odpowiednie filtry              |   8    |
| System       | 11a_1 | Stwierdza, iż wartość parametru wykracza poza przyjęty zakres                                  |        |
| System       | 11a_2 | Ustawia wartość maksymalną / minimalną parametru w zależności od wprowadzonych danych          |   12   |

### 4. Wymagania funkcjonalne i niefunkcjonalne

#### Wymagania funkcjonalne:

- Przetwarzanie równoległe
- Wczytywanie obrazów
- Przetwarzanie obrazów
- Wybór filtrów wraz z parametrami
- Zapis przetworzonego obrazu do pliku
- Automatycznie generowany podgląd przetworzonego obrazu z wybranymi filtrami


#### Wymagania niefunkcjonalne:

- Wydajne przetwarzanie obrazów przy użyciu równoległego przetwarzania
- Skalowanie aplikacji
- Łatwość w użyciu
- Przetwarzanie jednego obrazu równocześnie

### 5. System kontroli wersji i hosting
- **System kontroli wersji:** GitHub

### 6. Raport z metodologii programowania zwinnego
- **Platforma do zarządzania projektem:** Jira
- **Link do boardu:** [Jira Board](https://ireneuszk16.atlassian.net/jira/software/projects/ADGR/boards/34)


## Etap II oraz III

### 1. Projekt zawierający wybrane funkcjonalności
+ Równoległe przetwarzanie obrazów rastrowych przy użyciu T-API, biblioteki OpenCV, wykorzystujące OpenCL do wspieranych filtrów
+ Wykorzystanie GPU dla wspieranych filtrów i gdy pozwala na to sprzęt użytkownika, w przeciwnym wypadku powrót do  wykorzystania CPU
+ Kluczowe wykorzystanie wzorców projektowych:
  + Metoda wytwórcza (Fabryka)
  + Strategia
  + Adapter
  + Kompozyt
  + Polecenie
  + Pamiątka
  + Singleton
  + Fasada
  + Mediator
  + Obserwator
  + Pełnomocnik
  + Dekorator
+ Możliwość wgrywania obrazów, w różnych formatach pliku, za pomocą opcji z menu, bądź przeciągnięcia i upuszczenia pliku na aplikacji
+ Możliwość zapisu przetworzonych obrazów do różnych formatów plików
+ 12 dostępnych filtrów wraz z odpowiednimi parametrami, a wśród nich m.in.:
  + Rozmycia
  + Operacje morfologiczne
  + Zmiana jasności / kontrastu
  + Zmiana rozmiaru
  + Detekcja krawędzi
  + Odwrócenie kolorów
+ Kolejka filtrów pozwalająca na dodanie kilku filtrów w ramach jednej operacji
  + Możliwość zmiany kolejności operacji wśród kolei
  + Możliwość usuwania operacji z kolejki
  + Możliwość ukrycia i ponownego pokazania wpływu określonej operacji na obraz bez konieczności jej usuwania
+ Możliwość zapisu i wczytania aktualnej kolejki filtrów wraz z ich parametrami, dzięki czemu możliwe jest szybkie zastosowanie przygotowanych filtrów na innych obrazach
+ Historia operacji wyświetlająca wszystkie zastosowane dla danego obrazu kolejki filtrów
+ Możliwość cofania i przywracania zastosowanych do danego obrazu kolejek filtrów
+ Podgląd na żywo zmian, jakie wywołają dodawane do kolejki filtry, a także ich parametry, z możliwością natychmiastowej analizy ich wpływu na obraz
+ Pełny i zgodny styl aplikacji z wieloma własnymi elementami czy ikonami, a także fontami
+ Testy jednostkowe (oraz GUI) pokrywające 77% kodu
+ Własna ikona aplikacji

### 2. Opis klas i metod

---

#### `main.py`

**Opis:**  
Plik uruchamiający aplikację. Sprawdza dostępność OpenCL i inicjuje główne okno aplikacji GUI przy użyciu PyQt5.

**Funkcje:**

- `main()`  
  Inicjalizuje aplikację Qt (`QApplication`), tworzy i wyświetla główne okno (`MainWindow`), a następnie uruchamia główną pętlę aplikacji.

---

#### `AdaptiveThresholdFilter`

**Opis:**  
Filtr wykonujący adaptacyjne progowanie obrazu (`cv2.adaptiveThreshold`), przekształcający obraz do skali szarości i binaryzujący go lokalnie.

**Metody:**

- `apply(image, maxval, adaptive_method, threshold_type, block_size, C)`  
  Wykonuje progowanie adaptacyjne z wybranym typem metody (Mean lub Gaussian) i progu (Binary lub Binary Inv).

- `get_name()`  
  Zwraca nazwę filtra: `"Adaptive Threshold"`.

- `get_params_schema()`  
  Zwraca listę słowników opisujących parametry: `maxval`, `adaptive_method`, `threshold_type`, `block_size`, `C`.

---

#### `BlurFilter`

**Opis:**  
Filtr stosujący uśredniające rozmycie obrazu (ang. *uniform blur*) za pomocą `cv2.blur`.

**Metody:**

- `apply(image, ksize)`  
  Nakłada filtr rozmycia z jądrem o rozmiarze `ksize`.

- `get_name()`  
  Zwraca nazwę filtra: `"Blur"`.

- `get_params_schema()`  
  Zwraca listę parametrów, w tym `ksize` jako rozmiar jądra.

---

#### `BrightnessContrastFilter`

**Opis:**  
Filtr pozwalający na dostosowanie jasności i kontrastu obrazu za pomocą funkcji `cv2.convertScaleAbs`.

**Metody:**

- `apply(image, brightness, contrast)`  
  Zmienia jasność (`beta`) i kontrast (`alpha`) obrazu zgodnie z podanymi wartościami.

- `get_name()`  
  Zwraca nazwę filtra: `"Brightness/Contrast"`.

- `get_params_schema()`  
  Udostępnia dwa parametry: `brightness` i `contrast`, każdy z zakresem wartości.

---

#### `CannyEdgeFilter`

**Opis:**  
Filtr detekcji krawędzi z wykorzystaniem algorytmu Canny'ego (`cv2.Canny`), poprzedzony konwersją obrazu do skali szarości.

**Metody:**

- `apply(image, threshold1, threshold2)`  
  Przekształca obraz do skali szarości, wykonuje detekcję krawędzi, a następnie przekształca wynik do formatu BGR.

- `get_name()`  
  Zwraca nazwę filtra: `"Canny Edge"`.

- `get_params_schema()`  
  Parametry `threshold1` i `threshold2` do konfiguracji działania algorytmu.

---

#### `DilateFilter`

**Opis:**  
Filtr stosujący operację dylatacji — morfologiczne rozszerzenie białych obszarów obrazu (`cv2.dilate`).

**Metody:**

- `apply(image, kernel_size, shape, iterations)`  
  Tworzy jądro strukturalne o wybranym kształcie (prostokąt, krzyż, elipsa) i wielkości, a następnie wykonuje operację dylatacji odpowiednią ilość razy.

- `get_name()`  
  Zwraca nazwę filtra: `"Dilate"`.

- `get_params_schema()`  
  Udostępnia parametry: `kernel_size`, `shape`, `iterations`.

---

- Wszystkie klasy filtrów dziedziczą po abstrakcyjnej klasie `Filter` z modułu `core.filter_base`, co gwarantuje spójność interfejsu (`apply()`, `get_name()`, `get_params_schema()`).
- Rejestracja każdego filtra odbywa się przez `FilterFactory.register_filter(...)`, co umożliwia dynamiczne tworzenie i wykorzystanie filtrów w aplikacji GUI.

---

#### `ErodeFilter`

**Opis:**  
Filtr wykonujący operację erozji morfologicznej (`cv2.erode`), czyli "ścieranie" białych obszarów obrazu, co zmniejsza jasne elementy.

**Metody:**

- `apply(image, kernel_size, shape, iterations)`  
  Tworzy jądro strukturalne na podstawie wybranego kształtu i rozmiaru, a następnie wykonuje erozję obrazu określoną liczbę razy.

- `get_name()`  
  Zwraca nazwę filtra: `"Erode"`.

- `get_params_schema()`  
  Zwraca schemat parametrów: `kernel_size`, `shape`, `iterations`.

---

#### `GaussianBlurFilter`

**Opis:**  
Filtr wykonujący rozmycie Gaussa (`cv2.GaussianBlur`), używany do wygładzania obrazu z zachowaniem naturalnego efektu rozmycia.

**Metody:**

- `apply(image, ksize)`  
  Wykonuje rozmycie obrazu za pomocą jądra Gaussa o zadanym rozmiarze (musi być nieparzysty).

- `get_name()`  
  Zwraca nazwę filtra: `"Gaussian Blur"`.

- `get_params_schema()`  
  Udostępnia jeden parametr: `ksize` — rozmiar jądra.

---

#### `MedianBlurFilter`

**Opis:**  
Filtr wykonujący medianowe rozmycie (`cv2.medianBlur`), skuteczny w redukcji szumu soli i pieprzu bez dużego rozmycia krawędzi.

**Metody:**

- `apply(image, ksize)`  
  Wykonuje medianowe rozmycie obrazu z jądrem o określonym (nieparzystym) rozmiarze.

- `get_name()`  
  Zwraca nazwę filtra: `"Median Blur"`.

- `get_params_schema()`  
  Udostępnia parametr `ksize` — rozmiar jądra medianowego.

---

#### `MorphologyExFilter`

**Opis:**  
Filtr umożliwiający wykonanie zaawansowanych operacji morfologicznych (`cv2.morphologyEx`), takich jak: opening, closing, gradient, top hat i black hat.

**Metody:**

- `apply(image, op, kernel_size, shape, iterations)`  
  Wykonuje wybraną operację morfologiczną z odpowiednim jądrem i liczbą powtórzeń.

- `get_name()`  
  Zwraca nazwę filtra: `"MorphologyEx"`.

- `get_params_schema()`  
  Zwraca schemat parametrów:
  - `op` — typ operacji (np. Open, Close),
  - `kernel_size` — rozmiar jądra,
  - `shape` — kształt jądra (Rect, Cross, Ellipse),
  - `iterations` — liczba iteracji operacji.

---

#### `ResizeFilter`

**Opis:**  
Filtr do skalowania obrazu (`cv2.resize`) w poziomie i pionie z możliwością wyboru metody interpolacji.

**Metody:**

- `apply(image, fx, fy, interpolation)`  
  Skaluje obraz przy użyciu określonych współczynników `fx` i `fy`.  
  Metody interpolacji:
  - `0` – Nearest Neighbor (`INTER_NEAREST`)
  - `1` – Linear (`INTER_LINEAR`)
  - `2` – Cubic (`INTER_CUBIC`)
  - `3` – Area (`INTER_AREA`)
  - `4` – Lanczos (`INTER_LANCZOS4`)

- `get_name()`  
  Zwraca nazwę filtra: `"Resize"`.

- `get_params_schema()`  
  Zwraca schemat parametrów:
  - `fx` – skalowanie w osi X,
  - `fy` – skalowanie w osi Y,
  - `interpolation` – typ interpolacji (0–4).

---

#### `ThresholdFilter`

**Opis:**  
Filtr wykonujący progowanie obrazu na stałym poziomie (`cv2.threshold`), przekształcający obraz na wersję binarną lub zredukowaną.

**Metody:**

- `apply(image, thresh, maxval, type)`  
  Konwertuje obraz na odcienie szarości (jeśli jest kolorowy), a następnie stosuje progowanie z wybraną metodą. Wynik zostaje przekształcony z powrotem do BGR, jeśli obraz wejściowy był kolorowy.  
  Typy progowania:
  - `0` – BINARY
  - `1` – BINARY_INV
  - `2` – TRUNC
  - `3` – TOZERO
  - `4` – TOZERO_INV

- `get_name()`  
  Zwraca nazwę filtra: `"Threshold"`.

- `get_params_schema()`  
  Zwraca schemat parametrów:
  - `thresh` – wartość progowa,
  - `maxval` – maksymalna wartość przypisywana pikselom,
  - `type` – tryb progowania (0–4).

---

#### MainWindow

**Opis:**  
Główna klasa GUI oparta na `QMainWindow`, odpowiadająca za interfejs użytkownika, interakcję z obrazem oraz zarządzanie kolejką filtrów i historią.

**Główne komponenty GUI:**

- **Lewy panel**
  - `QComboBox filter_combo` – lista dostępnych filtrów.
  - `param_panel` – dynamicznie generowany panel parametrów dla wybranego filtra.
  - `add_to_queue_btn` – przycisk dodający filtr z parametrami do kolejki.
  - `queue_list` – lista filtrów w kolejce (`QListWidget`) z możliwością przeciągania.
  - `apply_filters_btn` – zastosowanie filtrów z kolejki.
  - `save_image_btn` – zapis obrazu po przetworzeniu.
  - `undo_button`, `redo_button` – cofanie i ponawianie operacji.

- **Środkowy panel (podgląd obrazów)**
  - `groupbox_committed` – oryginalny obraz (z możliwością przeciągnięcia i upuszczenia pliku).
  - `groupbox_preview` – podgląd obrazu po zastosowaniu filtrów.

- **Prawy panel (historia)**
  - `history_list` – historia operacji (`QListWidget`).

**Funkcje główne:**

- Ładowanie i zapisywanie  
  - `open_image()` – otwarcie obrazu z pliku.  
  - `save_image()` – zapis aktualnego podglądu obrazu.  
  - `save_filter_queue()` / `load_filter_queue()` – zapis i wczytanie kolejki filtrów.

- Zarządzanie filtrami  
  - `on_filter_changed()` – wywoływane po zmianie wybranego filtra.  
  - `get_filter_params()` – pobranie parametrów z dynamicznego formularza.  
  - `add_filter_to_queue()` – dodanie filtra do kolejki.  
  - `update_queue_display()` – odświeżenie widoku kolejki filtrów.

- Historia  
  - `undo()` / `redo()` – cofanie lub ponawianie ostatnich zmian.

- Podgląd  
  - `debounced_update_preview()` / `_do_update_preview()` – aktualizacja podglądu obrazu po zmianie parametrów.

**Obsługa zdarzeń:**

- Drag-and-drop  
  - Obsługa przeciągania i upuszczania plików graficznych do `groupbox_committed`.

- Zdarzenia GUI  
  - Zmiana filtra, kliknięcia w kolejkę filtrów, użycie przycisków: zastosowania, zapisu, cofnięcia itp.

**Zarządzanie obiektami:**

- `image_doc` – instancja `ImageDocument` przechowująca bieżący obraz.  
- `filter_queue` – lista `(FilterPreset, repeat_number)`.  
- `history` – instancja `HistoryManager` do zarządzania historią zmian.  
- `filter_combo`, `param_widgets`, `param_layout` – komponenty GUI dynamicznego interfejsu parametrów.

**Parametry filtrów:** 
Dynamicznie budowane formularze dla każdego filtra na podstawie jego schematu (`get_params_schema`), wspierane typy:  
- `int` → `QSpinBox`  
- `float` → `QDoubleSpinBox`  
- `str` → `QLineEdit`  
- `bool` → `QCheckBox`

**Metody:**

- `_add_queue_item_buttons(self, idx, order, fname, show_num, repeat_number)`  
  Tworzy i dodaje przyciski do elementu kolejki: `↑`, `↓` oraz `🗑️`, które umożliwiają przesuwanie i usuwanie filtru. Wyłącza odpowiednie przyciski na początku i końcu listy.

- `on_queue_item_clicked(self, item)`  
  Obecnie pusta metoda — zarezerwowana na przyszłe użycie przy kliknięciu na element kolejki.

- `remove_queue_item(self, index)`  
  Usuwa filtr z kolejki po jego indeksie, jeśli znajduje się w dozwolonym zakresie. Następnie odświeża wyświetlanie kolejki.

- `move_queue_item(self, from_index, to_index)`  
  Zmienia pozycję filtra w kolejce, przesuwając go z jednej pozycji na inną. Odświeża kolejkę po zmianie.

- `apply_queue(self)`  
  Nakłada wszystkie filtry z kolejki na obraz. Tworzy stos filtrów i wykonuje komendę `CompositeFilterStackCommand`. Czyści kolejkę, odświeża historię i podgląd.

- `open_image(self)`  
  Otwiera okno dialogowe do wyboru obrazu i ładuje wybrany plik poprzez `_load_image`.

- `_load_image(self, file_path)`  
  Ładuje obraz z dysku, resetuje kolejkę, historię i stan interfejsu użytkownika. Ustawia załadowany obraz jako obraz „zatwierdzony”.

- `dragEnterEvent(self, event)`  
  Obsługuje przeciąganie pliku nad aplikację. Akceptuje tylko lokalne pliki graficzne.

- `dropEvent(self, event)`  
  Obsługuje upuszczenie pliku graficznego na okno aplikacji. Automatycznie ładuje obraz.

- `_update_filter_add_enabled(self)`  
  Włącza/wyłącza przyciski i pola interfejsu związane z dodawaniem filtru, zależnie od stanu załadowania obrazu i wybranego filtru.

- `save_image(self)`  
  Otwiera okno zapisu obrazu. Obsługuje wiele formatów. Pokazuje ostrzeżenie, jeśli brak obrazu.

- `save_filter_queue(self)`  
  Zapisuje bieżącą kolejkę filtrów do pliku JSON. Pokazuje komunikat, jeśli kolejka jest pusta.

- `load_filter_queue(self)`  
  Ładuje kolejkę filtrów z pliku JSON. Ustawia odpowiednie numery powtórzeń filtrów i odświeża interfejs.

- `undo(self)`  
  Cofa ostatnią akcję z historii. Odświeża obraz, podgląd, historię oraz przyciski cofania/ponawiania.

- `redo(self)`  
  Ponawia cofniętą akcję. Aktualizuje obraz, podgląd i historię, jeśli możliwe.

- `_display_committed(self, img: np.ndarray)`  
  Wyświetla aktualny zatwierdzony obraz (`committed_image`). Jeśli obraz jest pusty, pokazuje placeholder. W przeciwnym razie renderuje obraz z użyciem `QPixmap`.

- `_display_preview(self, img: np.ndarray)`  
  Wyświetla podgląd obrazu. Renderuje wynik działania filtrów, które są w kolejce oraz (opcjonalnie) filtru wstępnego z panelu.

- `debounced_update_preview(self, candidate=False)`  
  Uruchamia timer opóźnionego podglądu (150 ms). Opcjonalnie zaznacza, że podgląd ma uwzględniać wybrany, ale jeszcze nie dodany filtr.

- `_do_update_preview(self)`  
  Tworzy obraz z zastosowaniem filtrów z kolejki. Jeżeli `candidate` ustawione, stosuje także filtr z panelu wyboru. Wynik wyświetlany jest jako podgląd.

- `update_undo_redo_buttons(self)`  
  Włącza lub wyłącza przyciski „Cofnij” i „Ponów”, w zależności od stanu stosu historii.

- `update_history_display(self)`  
  Odświeża listę historii w interfejsie użytkownika. Pokazuje tylko operacje do bieżącego indeksu w historii.

---

#### Command

**Opis:** 
Abstrakcyjna klasa bazowa dla poleceń (command pattern). Definiuje podstawowy interfejs dla poleceń operujących na obrazach, z funkcjami do wykonania, cofania oraz serializacji.

**Metody:**  
- `execute()` – wykonuje operację.  
- `undo()` – cofa wykonane działanie.  
- `to_dict()` – serializuje polecenie do słownika.  
- `from_dict(cls, d, image_document)` – tworzy instancję polecenia z danych słownikowych.

---

#### CompositeFilterStackCommand

**Opis:**  
Polecenie stosujące zestaw presetów filtrów do obrazu. Obsługuje wykonanie, cofanie i ponowne wykonanie (redo), przechowując stan obrazu przed i po zastosowaniu filtrów.

**Metody:**  
- `execute()` – stosuje presety filtrów na obrazie lub odtwarza wynik przy ponownym wykonaniu.  
- `undo()` – przywraca obraz do stanu sprzed wykonania filtrów.  
- `to_dict()` – serializuje polecenie z listą presetów filtrów.  
- `from_dict(cls, d, image_document)` – odtwarza polecenie z danych słownikowych.

---

#### Filter

**Opis:**  
Abstrakcyjna klasa bazowa dla filtrów obrazów, definiująca interfejs do nakładania filtru oraz pobierania metadanych.

**Metody:**  
- `apply(image, **kwargs)` – nakłada filtr na obraz.  
- `get_name()` – zwraca unikalną nazwę filtru.  
- `get_params_schema()` – zwraca schemat parametrów filtru.

---

#### FilterFactory

**Opis:**  
Fabryka odpowiedzialna za rejestrację i tworzenie instancji filtrów po nazwie. Automatycznie opakowuje filtry w dekorator wspierający akcelerację OpenCL.

**Metody:**
- `register_filter(filter_cls)` – rejestruje klasę filtru w fabryce.  
- `create_filter(name)` – tworzy instancję filtru o podanej nazwie, opakowaną w `OpenCLDecorator`.

---

#### FilterPreset

**Opis:** 
Reprezentuje pojedynczy preset filtru z nazwą i parametrami.

**Metody:**  
- `to_dict()` – serializuje preset do słownika.  
- `from_dict(cls, d)` – tworzy preset z danych słownikowych.

---

#### FilterStack

**Opis:**
Kolekcja presetów filtrów, reprezentująca stos filtrów do zastosowania kolejno.

**Metody:**
- `add_preset(preset)` – dodaje preset do stosu.  
- `to_dict()` – serializuje stos do słownika.  
- `from_dict(cls, d)` – tworzy stos filtrów z danych słownikowych.

---

#### HistoryManager

**Opis:**
Zarządza historią wykonywanych poleceń, umożliwiając operacje cofania i ponawiania (undo/redo).

**Metody:**  
- `do(command)` – wykonuje polecenie i dodaje je do historii.  
- `undo()` – cofa ostatnie polecenie.  
- `redo()` – ponawia ostatnie cofnięte polecenie.  
- `can_undo()` – sprawdza, czy można cofnąć.  
- `can_redo()` – sprawdza, czy można ponowić.

---

#### ImageDocument

**Opis:**  
Reprezentuje obraz załadowany do aplikacji wraz z powiązaną ścieżką pliku. Odpowiada za ładowanie i zapisywanie obrazów.

**Metody:** 
- `load_image(file_path)` – ładuje obraz z pliku (wspiera formaty TIFF, GIF przez Pillow).  
- `save_image(file_path=None)` – zapisuje obraz do pliku.  
- `get_image()` – zwraca aktualny obraz.  
- `set_image(image)` – ustawia aktualny obraz.  
- `get_file_path()` – zwraca ścieżkę aktualnego pliku.  
- `to_dict()` – serializuje ścieżkę obrazu do słownika.  
- `from_dict(d)` – ładuje obraz na podstawie danych słownikowych.

---

#### OpenCLDecorator

**Opis:**  
Dekorator filtrów, który próbuje wykonać operację na GPU (OpenCL). Jeśli GPU nie jest dostępne lub wystąpi błąd, wykonuje operację na CPU.

**Metody:**  
- `apply(img, **params)` – stosuje filtr na obrazie, preferując akcelerację GPU.  
- `get_params_schema()` – przekazuje schemat parametrów dekorowanego filtru.  
- `get_name()` – przekazuje nazwę dekorowanego filtru.

---


### 3. Opracowanie koncepcji wizualnej programu – proponowane zastosowanie Figma

[https://www.figma.com/design/NxNfAw8zpcd3zEzIPjav2y/memory?node-id=0-1&p=f&t=y0B6bFHkbsE1IE45-0](https://www.figma.com/design/EWlIDDoXYeZeDpLzaO24Tt/RasTry?node-id=0-1&p=f&t=t2kzhIx3g8HzgJdI-0)

![Screenshot 2025-05-27 060647](https://github.com/user-attachments/assets/b9a464cf-81bd-4f6c-8f21-764b4969267d)


### 4. Raport ze stosowania metodologii programowania zwinnego
- **Platforma do zarządzania projektem:** Jira
- **Link do boardu:** [Jira Board](https://ireneuszk16.atlassian.net/jira/software/projects/ADGR/boards/34)
