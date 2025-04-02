[![Open in Codespaces](https://classroom.github.com/assets/launch-codespace-2972f46106e565e64193e422d61a12cf1da4916b45550586e14ef0a7c637dd04.svg)](https://classroom.github.com/open-in-codespaces?assignment_repo_id=18780601)

# Grafika Wektorowa - Dokumentacja

## Etap I

### 1. Wstępny opis działania programu
TODO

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
  subgraph Grafika_Wektorowa
  case01; case02; case03; case04; case05; case06; case11; case12; case13; case14; case15; case16; case17; case18; case21; case22
  end
  actor2 -.-> Grafika_Wektorowa 
```

#### Opis przypadków użycia
TODO

### 4. Wymagania funkcjonalne i niefunkcjonalne

#### Wymagania funkcjonalne:
TODO

#### Wymagania niefunkcjonalne:
TODO

### 5. System kontroli wersji i hosting
- **System kontroli wersji:** GitHub

### 6. Raport z metodologii programowania zwinnego
- **Platforma do zarządzania projektem:** Jira
- **Link do boardu:** [Jira Board](https://ireneuszk16.atlassian.net/jira/software/projects/ADGR/boards/34)
