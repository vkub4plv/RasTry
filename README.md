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


## Etap II

### 1. Projekt zawierający wybrane funkcjonalności
**Wersja robocza aplikacji zawierająca:**
+ Równoległe przetwarzanie obrazów rastrowych przy użyciu T-API, biblioteki OpenCV, wykorzystujące OpenCL do wspieranych filtrów
+ Wykorzystanie GPU dla wspieranych filtrów i gdy pozwala na to sprzęt użytkownika, w przeciwnym wypadku powrót do  wykorzystania CPU
+ Parę podstawowych wzorców projektowych takich jak dekorator, fabryka i polecenie
+ Możliwość wgrywania obrazów, w różnych formatach pliku, za pomocą opcji z menu, bądź przeciągnięcia i upuszczenia pliku na aplikacji
+ Możliwość zapisu przetworzonych obrazów do różnych formatów plików
+ 11 dostępnych filtrów wraz z odpowiednimi parametrami, a wśród nich m.in.:
  + Rozmycia
  + Operacje morfologiczne
  + Zmiana jasności / kontrastu
  + Zmiana rozmiaru
  + Detekcja krawędzi
+ Kolejka filtrów pozwalająca na dodanie kilku filtrów w ramach jednej operacji
  + Możliwość zmiany kolejności operacji wśród kolei
  + Możliwość usuwania operacji z kolejki
+ Możliwość zapisu i wczytania aktualnej kolejki filtrów wraz z ich parametrami, dzięki czemu możliwe jest szybkie zastosowanie przygotowanych filtrów na innych obrazach
+ Historia operacji wyświetlająca wszystkie zastosowane dla danego obrazu kolejki filtrów
+ Możliwość cofania i przywracania zastosowanych do danego obrazu kolejek filtrów
+ Podgląd na żywo zmian, jakie wywołają dodawane do kolejki filtry, a także ich parametry, z możliwością natychmiastowej analizy ich wpływu na obraz

### 2. Opis klas i metod

TODO

### 3. Opracowanie koncepcji wizualnej programu – proponowane zastosowanie Figma

[https://www.figma.com/design/NxNfAw8zpcd3zEzIPjav2y/memory?node-id=0-1&p=f&t=y0B6bFHkbsE1IE45-0](https://www.figma.com/design/EWlIDDoXYeZeDpLzaO24Tt/RasTry?node-id=0-1&p=f&t=t2kzhIx3g8HzgJdI-0)

![Screenshot 2025-05-27 060647](https://github.com/user-attachments/assets/b9a464cf-81bd-4f6c-8f21-764b4969267d)


### 4. Raport ze stosowania metodologii programowania zwinnego
- **Platforma do zarządzania projektem:** Jira
- **Link do boardu:** [Jira Board](https://ireneuszk16.atlassian.net/jira/software/projects/ADGR/boards/34)
