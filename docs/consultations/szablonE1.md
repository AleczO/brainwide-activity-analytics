# Etap 1 – Analiza dziedziny i wstępny projekt modelu wielowymiarowego

## Zadanie – Analiza dziedziny i cel projektu

### 1.1. Tytuł projektu

**brainwide-activity-analytics** – system Business Intelligence do wielowymiarowej analizy aktywności neuronów i jakości danych eksperymentalnych z projektu IBL Brain-Wide Map.

### 1.2. Ogólny opis domeny

Domena projektu obejmuje **eksperymentalną neuronaukę obliczeniową**, a konkretnie wielkoskalowe badania aktywności mózgu podczas podejmowania decyzji. Dane pochodzą z międzynarodowego konsorcjum **International Brain Laboratory (IBL)**, które w ramach projektu *Brain-Wide Map* (publikacja w *Nature*, 2025) połączyło 12 laboratoriów pracujących według jednego, ustandaryzowanego protokołu badawczego.

Podstawowe pojęcia domeny:
- **Neuron i spike (impuls):** neuron to podstawowa komórka układu nerwowego przekazująca informacje za pomocą krótkich impulsów elektrycznych zwanych spike'ami.
- **Sonda Neuropixels:** krzemowa elektroda umieszczana w mózgu myszy, rejestrująca aktywność elektryczną jednocześnie w wielu strukturach anatomicznych wzdłuż całej swojej długości.
- **Jednostka (unit):** estymacja aktywności pojedynczego neuronu wyodrębniona algorytmicznie (proces *spike sortingu*) z mieszanki sygnałów nagranych przez sondę. Każda jednostka podlega ocenie jakości.
- **Region mózgu (atlas Allen CCF):** ustandaryzowana, hierarchiczna mapa anatomiczna mózgu myszy, do której przypisywane są jednostki na podstawie badań histologicznych po zakończeniu nagrania.
- **Sesja:** pojedyncze nagranie eksperymentalne (ok. 40–95 minut) przeprowadzone na jednej myszy, obejmujące kilkaset powtórzeń zadania.
- **Próba (trial):** pojedyncze powtórzenie zadania wzrokowej dyskryminacji. Na ekranie po lewej lub prawej stronie pojawia się bodziec o określonym kontraście (od 100% do 0%). Mysz wskazuje stronę bodźca, obracając kółkiem; poprawny wybór nagradzany jest kroplą wody. Bodźce prezentowane są w blokach o zmiennym prawdopodobieństwie strony (50/50, 80/20, 20/80), co pozwala badać zarówno percepcję, jak i wpływ wcześniejszych doświadczeń.
- **Atlas komórkowy (Blue Brain Cell Atlas):** uzupełniający zbiór danych anatomicznych opisujący gęstość i proporcje typów komórek (np. neuronów pobudzających i hamujących) w poszczególnych regionach atlasu Allena.

### 1.3. Opis obszaru analizy wraz z uzasadnieniem

Obszarem analizy objętym przez system BI jest **aktywność elektryczna pojedynczych jednostek neuronowych w trakcie prób części zadaniowej eksperymentu**, wyrównana do momentu pojawienia się bodźca wzrokowego i zestawiona z kontekstem behawioralnym (parametry próby), eksperymentalnym (sesja, mysz, laboratorium) oraz anatomicznym (region mózgu i skład komórkowy).

**Uzasadnienie wyboru obszaru:**
- **Kluczowa wartość badawcza:** część zadaniowa stanowi rdzeń eksperymentu IBL – pozwala bezpośrednio wiązać aktywność mózgu z bodźcem, trudnością zadania, decyzją zwierzęcia i nagrodą (część pasywna nagrania, bez zadania decyzyjnego, została celowo wyłączona z zakresu).
- **Wsparcie decyzji badawczych i jakościowych:** surowe nagrania liczą dziesiątki milionów spike'ów na sondę i wykazują istotne zróżnicowanie jakości między sondami i laboratoriami (tylko 13,4% jednostek spełnia wszystkie kryteria jakości IBL). System BI umożliwia badaczom szybkie wytypowanie wiarygodnych regionów i sesji bez pisania powtarzalnych skryptów na surowych plikach.
- **Jednoznaczność modelu:** koncentracja na jednym głównym procesie pomiarowym pozwala zbudować spójny schemat gwiazdy o jasno zdefiniowanym ziarnie.

### 1.4. Docelowi użytkownicy

System projektowany jest dla dwóch komplementarnych grup użytkowników:

1. **Neurobiolog (odbiorca główny)**
   - *Charakterystyka:* naukowiec zajmujący się badaniami podstawowymi układu nerwowego na poziomie populacji neuronów. Nie pisze zapytań SQL do surowych danych; oczekuje gotowych, interaktywnych zestawień.
   - *Oczekiwania:* przeglądanie zagregowanej częstotliwości wyładowań w przekroju regionów mózgu, warunków zadania (kontrast, blok, wynik próby) oraz cech anatomicznych (skład komórkowy z Cell Atlas), z możliwością filtrowania (*slice & dice*) w celu wskazania struktur do dalszej analizy statystycznej.

2. **Badacz obliczeniowy (odbiorca drugorzędny)**
   - *Charakterystyka:* analityk z zapleczem technicznym i statystycznym, odpowiedzialny za ocenę jakości, kompletności i reprezentatywności zbioru przed budową modeli obliczeniowych.
   - *Oczekiwania:* szybkie profilowanie zbioru z możliwością drążenia (*drill-down / roll-up*) od poziomu całego zbioru do laboratoriów, sesji i sond; ocena liczebności prób i jednostek dobrej jakości w regionach, identyfikacja efektów systematycznych między laboratoriami oraz wgląd w raporty testów jakości.

### 1.5. Zidentyfikowane procesy biznesowe (badawcze) w domenie

| Proces w domenie | Opis | Wpływ (*Impact*) | Uzasadnienie znaczenia dla użytkowników |
| --- | --- | --- | --- |
| **Aktywność neuronów podczas prób zadania decyzyjnego** *(wybrany do modelu BI)* | Rejestracja wyładowań pojedynczych jednostek w oknie czasowym wokół bodźca w trakcie kolejnych prób zadania wzrokowej dyskryminacji. | **High** | Bezpośrednio odpowiada na główne pytania neurobiologa (relacja mózg–bodziec–decyzja–anatomia) oraz pozwala badaczowi obliczeniowemu ocenić reprezentatywność danych w regionach. |
| **Przebieg behawioralny prób i skuteczność zwierzęcia** | Zapis zachowania myszy (czas reakcji, ruchy kółka, wybór, nagroda) niezależnie od sygnału elektrofizjologicznego. | **Medium** | Istotny kontekst dla aktywności neuronów (włączony jako atrybuty wymiaru `Próba` i `Sesja`); jako osobny proces nie realizuje głównego celu projektu, jakim jest analiza aktywności mózgu. |
| **Kontrola jakości akwizycji i spike sortingu** | Ocena poprawności nagrań, statusów QC kółka, kompletności logów oraz jakości wyizolowanych jednostek (`label`). | **High** | Kluczowy dla badacza obliczeniowego – bez odfiltrowania błędnych prób i słabych jednostek metryki populacyjne byłyby zafałszowane. Obsługiwany przez testy dbt i metadane wymiarów. |
| **Stymulacja pasywna po zakończeniu zadania** | Prezentacja bodźców wzrokowych bez udziału myszy w zadaniu decyzyjnym. | **Low** | Nie pozwala badać decyzji, nagrody ani oczekiwań zwierzęcia; poza zakresem systemu BI. |

### 1.6. Cel projektu

Celem projektu jest stworzenie kompletnego systemu BI (potok ELT, magazyn analityczny w modelu gwiazdy, warstwa prezentacji oraz moduł wsparcia AI), który umożliwia interaktywną analizę aktywności neuronów w mózgu myszy oraz kontrolę jakości danych z projektu IBL Brain-Wide Map wzbogaconych o Blue Brain Cell Atlas.

#### 1.6.1. Oczekiwania i szczegółowe potrzeby w zakresie wsparcia decyzyjnego

| Nr | Pytanie analityczne (OLAP) | Użytkownik | Wykorzystanie wyniku | Fakt / źródło | Miary | Wymiary |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Jak zmienia się średnia częstotliwość wyładowań w regionach mózgu w zależności od kontrastu (trudności) bodźca? | Neurobiolog | Identyfikacja struktur wrażliwych na siłę bodźca wzrokowego. | Aktywność jednostki w przedziale próby | Średnia częstotliwość wyładowań (Hz) | Region mózgu, Próba (kontrast) |
| 2 | Które struktury mózgowe wykazują największą różnicę aktywności między próbami zakończonymi sukcesem a próbami błędnymi? | Neurobiolog | Wybór regionów kodujących poprawność decyzji i nagrodę do analizy statystycznej. | Aktywność jednostki w przedziale próby | Średnia częstotliwość wyładowań (Hz) | Region mózgu, Próba (wynik próby) |
| 3 | Jak kształtuje się przebieg czasowy aktywności populacji neuronów (przed bodźcem vs po bodźcu) w wybranych regionach? | Neurobiolog | Rozróżnienie regionów reagujących wcześnie (sensorycznych) i późno (decyzyjnych/ruchowych). | Aktywność jednostki w przedziale próby | Średnia częstotliwość wyładowań (Hz), liczba spike'ów | Region mózgu, Przedział czasowy |
| 4 | Jak aktywność bazowa (przed bodźcem) regionów koreluje z ich składem komórkowym (udziałem neuronów hamujących)? | Neurobiolog | Powiązanie dynamiki elektrofizjologicznej z architekturą anatomiczną z Cell Atlas. | Aktywność jednostki w przedziale próby | Średnia częstotliwość wyładowań przed bodźcem (Hz) | Region mózgu (atrybuty Cell Atlas), Przedział czasowy (faza) |
| 5 | Czy aktywność wybranych regionów różni się między blokami prawdopodobieństwa (80/20 vs 50/50) przy bodźcach o zerowym kontraście? | Neurobiolog | Wskazanie obszarów kodujących wcześniejsze doświadczenie (oczekiwanie strony). | Aktywność jednostki w przedziale próby | Średnia częstotliwość wyładowań (Hz) | Region mózgu, Próba (blok, kontrast) |
| 6 | Jak różni się aktywność neuronów w zależności od strony prezentacji bodźca (lewa vs prawa) oraz wyboru dokonanego przez mysz? | Neurobiolog | Ocena lateralizacji reprezentacji bodźca i decyzji w mózgu. | Aktywność jednostki w przedziale próby | Średnia częstotliwość wyładowań (Hz) | Region mózgu, Próba (strona bodźca, wybór) |
| 7 | Czy występują różnice w średniej aktywności neuronów w kluczowych regionach między myszami różnej płci lub wieku? | Neurobiolog | Weryfikacja potencjalnych czynników zakłócających (confounders) przed publikacją wyników. | Aktywność jednostki w przedziale próby | Średnia częstotliwość wyładowań (Hz) | Region mózgu, Sesja (płeć, wiek myszy) |
| 8 | Które obszary mózgu mają wystarczającą reprezentację danych (liczbę dobrych jednostek i prób) do stabilnych analiz statystycznych? | Badacz obliczeniowy | Określenie progu odcięcia i selekcja regionów o odpowiedniej mocy statystycznej. | Aktywność jednostki w przedziale próby | Liczba unikalnych jednostek (`label = 1`), liczba prób | Region mózgu |
| 9 | Czy występują systematyczne różnice w średniej liczbie wyizolowanych jednostek dobrej jakości na sesję między 12 laboratoriami IBL? | Badacz obliczeniowy | Wykrycie efektu laboratorium (batch effect) i ocena porównywalności danych między placówkami. | Aktywność jednostki w przedziale próby / rejestr jednostek | Średnia liczba jednostek (`label = 1` i ogółem) na sesję | Sesja (laboratorium), Region mózgu |
| 10 | W których sesjach i laboratoriach odnotowano najwyższy odsetek braków w logach behawioralnych lub flag kwarantanny? | Badacz obliczeniowy | Wykluczenie lub oznaczenie sesji o niskiej jakości technicznej przed modelowaniem. | Rejestr prób i sesji (wymiary + raport jakości dbt) | Odsetek prób bez czasu ruchu, liczba flag kwarantanny / QC | Sesja (laboratorium, mysz, sesja), Próba (flaga jakości) |

#### 1.6.2. Zakres analizy – badane aspekty

Analiza zapytań z punktu 1.6.1 pokazuje, że wszystkie potrzeby informacyjne koncentrują się wokół **jednego głównego zdarzenia pomiarowego** – aktywności neuronu w określonym oknie czasowym pojedynczej próby – uzupełnionego o kontrolę kompletności i jakości na poziomie sesji, prób i jednostek.

**Podsumowanie elementów modelu wielowymiarowego (schemat gwiazdy):**

- **Fakt:** `fact_unit_activity` o ziarnie: **1 jednostka dobrej jakości (`label = 1`) × 1 przedział czasowy (w oknie od −0,5 s do +1,5 s względem bodźca `stimOn_times`) × 1 próba**. Przedziały bez wyładowań zapisywane są jawnie jako `0`, aby nie zawyżać średnich.
- **Miary:**
  - *Podstawowe (addytywne / póładdytywne w tabeli faktów):* liczba spike'ów (`spike_count`), długość przedziału (`bin_duration_s`).
  - *Pochodne (wyliczane w warstwie analitycznej):* średnia częstotliwość wyładowań w Hz (`SUM(spike_count) / SUM(bin_duration_s)`), liczba unikalnych jednostek (`COUNT(DISTINCT unit_key)`), liczba unikalnych prób (`COUNT(DISTINCT trial_key)`).
  - *Metryki jakości (z pełnych tabel wymiarów i testów dbt):* łączna liczba jednostek (w tym `label < 1`), odsetek prób z brakującym czasem ruchu, liczba flag kwarantanny.
- **Wymiary (5 wymiarów):**
  1. **Region mózgu** *(wymiar zgodny łączący IBL z Blue Brain Cell Atlas)*: akronim i nazwa Allen CCF, region nadrzędny, poziom hierarchii, główny podział mózgu, gęstości i udziały typów komórek (neurony pobudzające, hamujące, glej).
  2. **Jednostka:** identyfikator (`uuid`), głębokość, amplituda, metryki jakości, etykieta jakości (`label`), mapowanie w parcelacjach Allen / Beryl / Cosmos.
  3. **Próba:** numer próby, kontrast bodźca, strona bodźca, blok prawdopodobieństwa, wybór myszy, wynik (sukces/błąd), nagroda, flaga braku ruchu / kwarantanny.
  4. **Przedział czasowy:** numer przedziału względem bodźca, czas początku i końca, faza (przed bodźcem / po bodźcu).
  5. **Sesja** *(wymiar spłaszczony obejmujący nagranie, mysz i laboratorium)*: identyfikator sesji i myszy, laboratorium, instytucja, data, protokół, liczba prób, skuteczność, flaga QC kółka, płeć, wiek, masa i szczep myszy.

---

## Zadanie – Architektura rozwiązania

### Całościowy obraz przepływu danych

```
IBL Brain-Wide Map (ONE API: .npy, .pqt, .csv, JSON) ──┐
                                                       ├──> Ekstrakcja ──> Warstwa Bronze (Raw) ──> Transformacje i testy ──> Warstwa Silver & Gold (Model gwiazdy) ──> Warstwa prezentacji + AI
Blue Brain Cell Atlas (plik .csv, EPFL) ───────────────┘     (Python)      (Parquet lokalnie)        (dbt + testy dbt)         (DuckDB)                                   (Streamlit / Python)

                                                                           Orkiestracja i harmonogram: Dagster
```

### Dobór technologii dla każdej warstwy wraz z uzasadnieniem

| Warstwa | Wybrana technologia | Uzasadnienie wyboru |
| --- | --- | --- |
| **Ekstrakcja** | Python + ONE API | Jedyny oficjalny interfejs do pobierania danych IBL (pliki `.npy`, `.pqt`, `.csv`, metadane JSON); umożliwia również pobranie i parsowanie pliku `.csv` Blue Brain Cell Atlas w jednym środowisku. |
| **Warstwa pośrednia (Staging / Bronze)** | Pliki Apache Parquet na dysku lokalnym | Format kolumnowy czytany natywnie przez DuckDB bez osobnego importu; zapewnia trwałość i pracę offline (kluczowe przy zapowiadanym wycofaniu wspólnego konta publicznego IBL) oraz jest lżejszy w utrzymaniu niż osobna baza relacyjna przy realizacji jednoosobowej. |
| **Orkiestracja potoków** | Dagster | Lżejszy w uruchomieniu lokalnym niż Airflow; paradygmat zasobów danych (*assets*) naturalnie odwzorowuje przepływ Bronze → Silver → Gold i oferuje gotową integrację z dbt oraz polityki ponawiania (*retries*). |
| **Transformacje** | dbt + `dbt-duckdb` | Transformacje deklaratywne w SQL z automatyczną dokumentacją, grafem zależności (*lineage*) oraz spójnym podziałem na warstwy Silver (czyszczenie, kwarantanna) i Gold (model gwiazdy). |
| **Kontrola jakości** | Testy dbt | Dedykowane narzędzie kontroli jakości wbudowane w potok transformacji (walidacja unikalności, kompletności, dziedzin i integralności referencyjnej bez dodawania kolejnego komponentu infrastruktury). |
| **Magazyn analityczny** | DuckDB | Bezserwerowa, wysokowydajna baza kolumnowa działająca lokalnie; spełnia wymóg magazynu kolumnowego i bardzo szybko wykonuje agregacje OLAP na milionach wierszy faktów. |
| **Warstwa prezentacji** | Streamlit (Python) | Jednolity stos technologiczny z resztą projektu i bezpośredni, szybki odczyt z DuckDB; umożliwia budowę interaktywnych pulpitów (*slice & dice*, *drill-down*) oraz łatwe osadzenie modułu AI bez zewnętrznych serwerów BI. |

### Podejście oparte o aktualizacje

Wydanie IBL Brain-Wide Map 2025 jest zbiorem zamrożonym, dlatego **jednostką przyrostu danych jest sesja nagraniowa (`eid`)**, a nie znacznik czasu bieżącego:
- **Ładowanie wstępne (inicjalne):** pobranie i przetworzenie pierwszej partii sesji reprezentującej wybrane laboratoria i obszary mózgu.
- **Ładowanie przyrostowe (incremental):** przy kolejnym uruchomieniu potok porównuje katalog wydania z listą sesji obecnych już w magazynie (watermarking po `eid`) i przetwarza wyłącznie brakujące sesje, z zachowaniem idempotentności (brak duplikatów przy ponownym uruchomieniu).
- **Harmonogram odświeżania:** uruchamianie na żądanie w Dagsterze po dodaniu nowej puli sesji do konfiguracji.
- **Obsługa danych spóźnionych:** odpowiednikiem są sesje czasowo niedostępne na serwerze publicznym IBL (np. błąd HTTP przy pierwszym pobieraniu) – są rejestrowane w dzienniku pobierania (`download_log.csv`) i automatycznie doładowywane przy kolejnym uruchomieniu potoku.

---

## Zadanie – Zakres SI

Komponenty sztucznej inteligencji wkomponowane są w **warstwę prezentacji (Streamlit)** nad gotowym magazynem analitycznym DuckDB i działają wyłącznie w trybie *read-only* (bez wpływu na potok ETL i dane źródłowe).

### Zakres podstawowy (wchodzi w zakres projektu)
- **Asystent zapytań analitycznych (NL-to-SQL) dla neurobiologa:** użytkownik zadaje pytanie w języku naturalnym (np. *„Pokaż 5 regionów o najwyższej częstotliwości wyładowań dla kontrastu 100% w próbach poprawnych”*). Model językowy otrzymuje wyłącznie metadane schematu gwiazdy (nazwy tabel, kolumn i opisy z dbt), generuje zapytanie SQL (ograniczone do `SELECT`), wykonuje je na DuckDB i wyświetla wynik wraz z kodem SQL do weryfikacji.
- **Uzasadnienie:** bezpośrednio wspiera głównego użytkownika (neurobiologa nieznającego SQL), pozwalając na zadawanie pytań ad-hoc wykraczających poza predefiniowane filtry pulpitu.

### Rozwinięcie opcjonalne (poza zakresem minimalnym)
- **Automatyczna detekcja anomalii jakościowych dla badacza obliczeniowego:** model uczenia nienadzorowanego w Pythonie (np. Isolation Forest na zagregowanych metrykach sesji i sond) automatycznie flagujący sesje odbiegające od normy (nietypowo niski udział jednostek `label = 1`, wysoki udział `void`, ponadprzeciętne braki w logach) oraz generujący krótkie podsumowanie przyczyn flagowania na pulpicie jakości.

---

## Wnioski ogólne

1. **Spójność projektu:** wybrany proces pomiarowy (aktywność neuronów w próbach zadania decyzyjnego), dwa komplementarne źródła (IBL + Blue Brain Cell Atlas łączone po atlasie Allen CCF), 10 pytań OLAP oraz 5-wymiarowy schemat gwiazdy tworzą spójny ciąg analityczny bez zbędnego rozdrabniania modelu.
2. **Realne wyzwania danych:** wstępne profilowanie 480 sesji i próby 13 sesji potwierdziło istnienie konkretnych problemów jakościowych (tylko 13,4% jednostek `label = 1`, sesje bez prób lub z QC `CRITICAL`, sondy z wysokim udziałem `void`, pojedyncze naruszenia kolejności zdarzeń). Wbudowanie kwarantanny i testów dbt w potok jest kluczowe dla wiarygodności analiz.
3. **Wykonalność i gotowość do Etapu II:** ograniczenie wolumenu do jednostek dobrej jakości (redukcja ok. 7,5×) oraz przyrostowe ładowanie per sesja w lekkim stosie (Python + Parquet + Dagster + dbt + DuckDB + Streamlit) pozwala zrealizować w pełni działający system w ramach projektu jednoosobowego, przy zachowaniu architektury skalowalnej na większą liczbę sesji.
