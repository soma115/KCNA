# KCNA — Kubernetes and Cloud Native Associate

Notatki do nauki podstaw Kubernetes i ekosystemu cloud native. Szczegóły mogą zależeć od wersji klastra, dystrybucji i użytych dodatków.

## Spis treści

1. [Cloud native](#1-cloud-native)
2. [Architektura Kubernetes](#2-architektura-kubernetes)
3. [Workloady i planowanie](#3-workloady-i-planowanie)
4. [Sieć i usługi](#4-sieć-i-usługi)
5. [Przechowywanie danych](#5-przechowywanie-danych)
6. [Konfiguracja i bezpieczeństwo](#6-konfiguracja-i-bezpieczeństwo)
7. [Skalowanie i obserwowalność](#7-skalowanie-i-obserwowalność)
8. [Dostarczanie aplikacji i ekosystem](#8-dostarczanie-aplikacji-i-ekosystem)
9. [Manifesty i kubectl](#9-manifesty-i-kubectl)
10. [Szybkie porównania](#10-szybkie-porównania)
11. [Pojęcia uzupełniające](#11-pojęcia-uzupełniające)

## 1. Cloud native

### Podstawowe pojęcia

- **Cloud native** — sposób projektowania i uruchamiania aplikacji z myślą o automatyzacji, odporności, skalowaniu i częstych wdrożeniach. Nie oznacza wyłącznie chmury publicznej.
- **CNCF** (*Cloud Native Computing Foundation*) — fundacja hostująca i wspierająca projekty cloud native, w tym Kubernetes.
- **KCNA** (*Kubernetes and Cloud Native Associate*) — podstawowy certyfikat CNCF dotyczący Kubernetes i pojęć cloud native.
- **Monolit** — aplikacja wdrażana jako całość; jej części trudniej niezależnie skalować i wydawać.
- **Mikroserwisy** — mniejsze, luźno powiązane usługi wdrażane i skalowane niezależnie. Nie muszą być bezstanowe, choć bezstanowość ułatwia skalowanie.
- **Kontener** — izolowany proces współdzielący jądro systemu hosta; obraz zawiera aplikację i jej zależności. Kontener nie jest pełną maszyną wirtualną.
- **Docker** — popularne narzędzia do budowania i uruchamiania obrazów/kontenerów; Kubernetes nie wymaga silnika Docker.
- **Kubernetes** — platforma orkiestracji kontenerów: deklarujemy stan, a kontrolery starają się go utrzymywać.
- **Deklaratywność** — opisujemy *jaki stan* chcemy uzyskać; kontrolery uzgadniają stan rzeczywisty z deklarowanym. Imperatywność opisuje konkretne polecenia/kroki.

### Dystrybucje i rozszerzalność

- **Lokalne / lekkie klastry:** `kind`, `minikube`, `k3s`, `k3d`, `MicroK8s`.
- **Usługi zarządzane:** GKE (Google), EKS (AWS), AKS (Azure), OKE (Oracle), IKS (IBM), DOKS (DigitalOcean) i inne.
- **Dystrybucja zgodna z Kubernetes** przechodzi testy CNCF conformance; zgodność nie oznacza identycznych dodatków ani konfiguracji.
- **In-tree** — funkcja/integracja dostarczana w repozytorium Kubernetes. **Out-of-tree** — rozwijana osobno, np. sterownik CNI/CSI lub integracja dostawcy chmury.
- **CNI** — interfejs/pluginy sieciowe; **CSI** — interfejs/pluginy storage; **CRI** — interfejs między kubeletem a runtime kontenerów.
- Przykłady platform wieloklastrowych i dystrybucji: OpenShift, Rancher, VMware Tanzu, Azure Arc, Google Anthos. To nie zawsze usługi tego samego rodzaju co zarządzany klaster.

## 2. Architektura Kubernetes

Klaster składa się z **control plane** (zarządzanie stanem) i **węzłów roboczych** (uruchamianie Podów). W usługach zarządzanych control plane zwykle obsługuje dostawca.

### Control plane

- **kube-apiserver** — punkt wejścia do Kubernetes API; realizuje uwierzytelnianie, autoryzację i admission. Pozostałe komponenty odczytują/zapisują stan za pośrednictwem API Servera.
- **etcd** — spójny, rozproszony magazyn klucz-wartość przechowujący stan klastra. Dostęp do niego należy chronić; szyfrowanie at-rest wymaga konfiguracji.
- **kube-scheduler** — wybiera węzeł dla nieprzypisanego Poda, uwzględniając m.in. zasoby, affinity, selektory i taints. Nie przenosi działających Podów.
- **kube-controller-manager (Controller Manager)** — uruchamia wiele kontrolerów control plane, które obserwują zasoby przez API Server i uzgadniają stan rzeczywisty z deklarowanym. Należą do nich m.in.:
  - kontrolery **Deployment**, **ReplicaSet**, **ReplicationController**, **StatefulSet** i **DaemonSet** — zarządzają replikami oraz Podami;
  - kontrolery **Job** i **CronJob** — nadzorują zadania jednorazowe i cykliczne;
  - **Node controller** — monitoruje stan węzłów i reaguje na ich niedostępność;
  - kontrolery **Namespace**, **ServiceAccount** i **EndpointSlice** — obsługują przestrzenie nazw, konta usług oraz endpointy Service;
  - kontrolery **PersistentVolume** (wiążący PV i PVC), **ResourceQuota**, **garbage collection** i **TTL** — obsługują storage, limity oraz sprzątanie zasobów;
  - kontroler **HorizontalPodAutoscaler** — dostosowuje liczbę replik do skonfigurowanych metryk.
  Zestaw kontrolerów zależy od wersji i konfiguracji klastra; integracje z chmurą, np. load balancery, mogą być obsługiwane przez `cloud-controller-manager`.
- **cloud-controller-manager** — opcjonalna integracja z chmurą, np. cykl życia węzłów, trasy czy load balancery. Storage obsługują zwykle sterowniki CSI.
- **CoreDNS** — częsty dodatek klastra do rozwiązywania nazw Service i, zależnie od konfiguracji, Podów.

### Węzły robocze

- **kubelet** — agent węzła; dba o uruchomienie i utrzymanie przypisanych Podów.
- **Container runtime** — pobiera obrazy i uruchamia kontenery, np. `containerd` lub `CRI-O`.
- **kube-proxy** — w typowej instalacji programuje reguły przekazywania ruchu Service (np. `iptables`/IPVS); nie jest wymagany w każdej implementacji sieci.

### Przepływ żądań i stan

- Klient (`kubectl`) → API Server → uwierzytelnianie/autoryzacja/admission → odczyt lub zapis w etcd.
- Kontrolery i scheduler obserwują API Server i podejmują decyzje na podstawie deklarowanego stanu.
- Kubelet komunikuje się z API Serverem i uruchamia kontenery przez CRI z runtime. To nie jest jedna liniowa ścieżka `API Server → kubelet → CRI → kontener` dla każdego żądania.

### Zakres zasobów i metadane

- **Namespace** — logiczny zakres nazw i izolacji wielu zasobów; sam w sobie nie stanowi granicy bezpieczeństwa.
- **Zasoby klastrowe:** `Node`, `Namespace`, `PersistentVolume`, `StorageClass`, `ClusterRole`. **Namespaced:** `Pod`, `Service`, `Deployment`, `ConfigMap`, `Secret`, `Role`.
- **Label** — para klucz-wartość używana do identyfikowania i wybierania obiektów.
- **Selector** — reguła dopasowująca obiekty po labelach.
- **Annotation** — dodatkowe metadane; nie służy do selekcji.

## 3. Workloady i planowanie

### Pod

- **Pod** — najmniejsza jednostka wdrożeniowa; zawiera jeden lub więcej ściśle współpracujących kontenerów.
- Kontenery w Podzie współdzielą sieć (jeden IP i przestrzeń portów, komunikacja przez `localhost`) i mogą współdzielić zamontowane wolumeny.
- Pod jest ulotny: po usunięciu nowy Pod może mieć inny UID/IP. Zwykle zarządza nim kontroler.

### Kontrolery workloadów

| Obiekt | Zastosowanie i zachowanie |
|---|---|
| **Deployment** | Dla typowych aplikacji bezstanowych. Zarządza ReplicaSetami, aktualizacjami i rewizjami; domyślnie aktualizuje stopniowo (`RollingUpdate`). |
| **ReplicaSet** | Utrzymuje zadaną liczbę Podów pasujących do selektora; zwykle zarządza nim Deployment. |
| **StatefulSet** | Dla aplikacji wymagających stabilnej tożsamości i często osobnego wolumenu na replikę. Nazwy np. `db-0`, `db-1`; domyślnie skaluje uporządkowanie, ale istnieje `podManagementPolicy: Parallel`. |
| **DaemonSet** | Uruchamia Poda na każdym kwalifikującym się węźle lub wybranym zbiorze; np. agent logów. |
| **Job** | Uruchamia zadanie do ukończenia, zgodnie z liczbą wymaganych sukcesów i retry. |
| **CronJob** | Tworzy Job według harmonogramu cron. Zadania powinny być odporne na ponowienia. |

Deployment/ReplicaSet nie wymagają bezstanowości ani `ReadWriteMany`, ale są najczęściej używane dla wymiennych replik. StatefulSet nie konfiguruje samodzielnie replikacji/spójności bazy.

### Probes, zasoby i planowanie

- **Liveness probe** — niepowodzenie może spowodować restart kontenera.
- **Readiness probe** — decyduje, czy Pod może przyjmować ruch; niegotowy Pod nie jest gotowym endpointem Service.
- **Startup probe** — daje czas na start; do jej sukcesu kubelet nie wykonuje liveness/readiness.
- Zła liveness może wywoływać pętlę restartów; readiness steruje ruchem, nie restartem.
- **Requests** — zasoby wymagane przez kontener, brane pod uwagę przez scheduler. **Limits** — górne ograniczenia; limit CPU może throttlingować, limit pamięci może zakończyć kontener (`OOMKilled`).
- **`nodeSelector`** — prosty wybór węzła po labelach. **Node affinity** — bardziej elastyczne reguły wymagane lub preferowane.
- **Pod affinity/anti-affinity** — umieszcza Pody względem innych Podów i topologii; anti-affinity unika współlokacji.
- **Taint** odpycha Pody; **toleration** pozwala tolerować taint, ale sama nie wymusza umieszczenia na węźle.
- **PriorityClass / PodPriority** — priorytet liczbowy; scheduler może użyć preemption, by zwolnić miejsce dla ważniejszego Poda.
- **Scheduler profile** — zestaw pluginów w jednej instancji schedulera; Pod wybiera go przez `spec.schedulerName`. Osobny scheduler to osobny proces/konfiguracja.
- **Static Pod** — kubelet zarządza nim z lokalnego manifestu, często do bootstrapu control plane. **DaemonSet Pod** tworzy kontroler przez API Server.

## 4. Sieć i usługi

### Model sieciowy

- **CNI** — plugin sieciowy zapewnia adresację i łączność Podów; funkcje zależą od implementacji. Przykłady: Calico, Cilium, Flannel, AWS VPC CNI, Azure CNI.
- **Ingress (kierunek ruchu)** — przychodzący do klastra; **egress** — wychodzący z Poda/klastra.
- **NetworkPolicy** — reguły dozwolonego ruchu do/z wybranych Podów. Działa tylko z pluginem sieciowym egzekwującym te reguły.

### Service

**Service** zapewnia stabilny adres/nazwę dla zestawu Podów. Wybiera je labelami, a gotowe endpointy są publikowane głównie w obiektach EndpointSlice.

| Typ Service | Znaczenie |
|---|---|
| **ClusterIP** | Domyślny; wirtualny adres wewnątrz klastra. |
| **NodePort** | Port na węzłach (zwykle `30000–32767`); często podstawa dla LoadBalancer. |
| **LoadBalancer** | Prosi integrację środowiska o zewnętrzny load balancer; bez providera może nie otrzymać zewnętrznego adresu. MetalLB jest opcją dla bare metal. |
| **ExternalName** | Alias DNS (`CNAME`) do zewnętrznej nazwy; nie proxy'uje ruchu do Podów. |
| **Headless** (`clusterIP: None`) | Bez wirtualnego IP; DNS może zwracać adresy endpointów. Przydatny m.in. ze StatefulSet. |

- **EndpointSlice** — skalowalny podział endpointów Service na mniejsze obiekty; preferowana reprezentacja zamiast starszego `Endpoints`.
- **`externalTrafficPolicy: Cluster`** — ruch zewnętrzny może trafić do endpointu na innym węźle; źródłowy IP może zostać ukryty przez NAT.
- **`externalTrafficPolicy: Local`** — ruch tylko do lokalnych endpointów; zwykle zachowuje źródłowy IP, ale węzeł bez lokalnego endpointu nie obsłuży tego ruchu.
- **`internalTrafficPolicy: Cluster|Local`** — określa, czy ruch wewnętrzny może trafić do endpointów w całym klastrze, czy tylko lokalnych.
- `externalTrafficPolicy` i `internalTrafficPolicy` są ustawieniami Service; kube-proxy typowo programuje reguły ich obsługi.

### Ingress, Gateway API i proxy

- **Ingress** — obiekt opisujący reguły HTTP/HTTPS (host/ścieżka) do Service. Sam nie obsługuje ruchu; wymaga **Ingress Controllera** (np. NGINX Ingress Controller, Traefik, Contour).
- **Gateway API** — nowsze, bardziej ekspresyjne API routingu (m.in. HTTP/TCP); wymaga implementacji kontrolera.
- Zewnętrzny load balancer przed API Serverami może rozdzielać ruch klientów między wiele replik `kube-apiserver`.
- `kubectl proxy` tworzy lokalny proxy do API Servera. **API Server proxy** to osobna funkcja API pośrednicząca w dostępie do zasobów.
- **Envoy** — proxy L4/L7 obsługujące m.in. HTTP, gRPC, TCP i TLS; używane samodzielnie lub w service mesh.

## 5. Przechowywanie danych

- **Volume** — przestrzeń montowana w kontenerze. `emptyDir` jest tymczasowy: znika po usunięciu Poda, ale przetrwa restart kontenera w tym samym Podzie.
- **PersistentVolume (PV)** — zasób storage w klastrze, lokalny lub zewnętrzny.
- **PersistentVolumeClaim (PVC)** — żądanie storage; Pod korzysta z PVC, nie musi znać szczegółów providera.
- **StorageClass** — opis provisionera i parametrów dynamicznego tworzenia storage.
- **Dynamic provisioning** — PVC może spowodować automatyczne utworzenie PV przez sterownik.
- **`volumeBindingMode: Immediate`** — wiązanie/provisioning bez czekania na zaplanowanie Poda.
- **`WaitForFirstConsumer`** — odracza wiązanie/provisioning do pierwszego konsumenta, by uwzględnić topologię.
- **Access modes** — np. `ReadWriteOnce`, `ReadOnlyMany`, `ReadWriteMany`, `ReadWriteOncePod`; opisują obsługiwany sposób montowania, nie zawsze zapewniają blokadę zapisu aplikacji.
- **CSI** — interfejs i pluginy integrujące Kubernetes z systemami storage.
- StatefulSet `volumeClaimTemplates` tworzy osobny PVC dla każdej repliki (np. `db-data-db-0`). PVC zwykle pozostaje po usunięciu Poda; retencja po usunięciu StatefulSet zależy od polityki.

## 6. Konfiguracja i bezpieczeństwo

### Konfiguracja aplikacji

- **ConfigMap** — niepoufna konfiguracja, wstrzykiwana jako zmienne środowiskowe lub pliki.
- **Secret** — poufne dane, np. tokeny i hasła. Wartości są kodowane base64, co **nie jest szyfrowaniem**; domyślnie at-rest encryption w etcd może nie być włączone.
- Zmiana wartości użytej jako zmienna środowiskowa nie zmienia działającego procesu; zwykle potrzebny jest restart. Pliki z wolumenu aktualizują się z opóźnieniem (wyjątek m.in. `subPath`).
- Ogranicz RBAC do Secretów i skonfiguruj szyfrowanie at-rest odpowiednio do wymagań.

### Selektory

- **Label selector** wybiera po `metadata.labels`; annotation nie może być selektorem.
- `matchLabels` wymaga dokładnego dopasowania. `matchExpressions` obsługuje m.in. `In`, `NotIn`, `Exists`, `DoesNotExist` w obiektach, które dopuszczają wyrażenia (np. Deployment).
- Selector Service (`spec.selector`) jest mapą klucz-wartość; nie obsługuje `matchExpressions`.
- **Field selector** wybiera po obsługiwanych polach, np. `status.phase=Running` dla Podów.

### Dostęp i polityki

- **Authentication** — ustala, kim jest klient. **Authorization** — czy może wykonać działanie. **Admission** — waliduje/modyfikuje żądanie przed zapisem.
- **RBAC** — `Role`/`ClusterRole` definiują uprawnienia; `RoleBinding`/`ClusterRoleBinding` wiążą je z użytkownikiem, grupą lub ServiceAccount.
- **ServiceAccount** — tożsamość używana przez procesy w Podach do komunikacji z API.
- **SecurityContext** — ustawienia bezpieczeństwa Poda/kontenera, np. UID, capabilities, eskalacja uprawnień.
- **OPA / Gatekeeper** — silnik i integracja polityk; przez admission mogą np. wymagać labeli lub dozwolonych rejestrów obrazów.
- **ResourceQuota / LimitRange** — limity łączne dla Namespace / domyślne lub dozwolone zakresy zasobów kontenerów.
- **PodDisruptionBudget (PDB)** — minimalna dostępność lub maksymalna liczba niedostępnych Podów podczas dobrowolnych zakłóceń respektujących eviction API (np. drain). Nie chroni przed awariami ani każdym rodzajem usunięcia.

### Namespace i kontekst kubectl

```bash
kubectl get namespaces
kubectl config set-context --current --namespace=<namespace>
```

Namespace zapisany w bieżącym kontekście kubeconfig obowiązuje dla kolejnych poleceń tego kontekstu. Kubeconfig przechowuje konteksty, klastry i dane dostępu; typowa lokalizacja to `~/.kube/config`.

## 7. Skalowanie i obserwowalność

### Skalowanie

- **HPA** (*Horizontal Pod Autoscaler*) zmienia liczbę replik na podstawie CPU/pamięci lub metryk zewnętrznych; potrzebuje źródła metryk (np. Metrics Server dla typowych metryk zasobów).
- **VPA** (*Vertical Pod Autoscaler*) rekomenduje lub dostosowuje requests/limits; zastosowanie zmian może wymagać ponownego utworzenia Poda. Zwykle jest dodatkiem.
- **Autoscaling klastra** dodaje/usuwa węzły; to inny poziom niż HPA.

### Obserwowalność

- **Metrics** — wartości liczbowe w czasie. Prometheus typowo pobiera metryki modelem pull; Metrics Server udostępnia podstawowe metryki zasobów.
- **Logs** — zdarzenia aplikacji/systemu; `kubectl logs` służy do podglądu logów kontenerów. Przykładowe narzędzia zbierające: Fluent Bit.
- **Traces** — przepływ żądania przez wiele usług; OpenTelemetry to standardy i narzędzia, Jaeger to przykładowy backend.
- **Alerting** — powiadomienia o warunkach wykrytych na podstawie metryk/logów.

## 8. Dostarczanie aplikacji i ekosystem

- **GitOps** — deklarowany stan jest przechowywany w Git; agent w klastrze porównuje go ze stanem klastra i uzgadnia różnice.
- **Argo CD / Flux** — popularne kontrolery GitOps.
- **Helm** — menedżer pakietów; chart zawiera szablony i wartości, z których powstają manifesty.
- **CI/CD** — automatyzuje budowanie, testowanie i dostarczanie zmian.

### Service mesh

- **Service mesh** — warstwa komunikacji między usługami, np. mTLS, routing, retry, telemetria i kontrola ruchu. Przykłady: Istio, Linkerd, Consul.
- **Sidecar pattern** — dodatkowy proxy w Podzie przechwytujący skonfigurowany ruch. Nie każdy mesh używa sidecarów; istnieją podejścia ambient/sidecarless.
- **Istio** — współczesny control plane skupia się głównie w `istiod`, a data plane często realizuje Envoy. Dawne Pilot, Citadel i Galley opisują scalone funkcje; Mixer usunięto z nowoczesnych wersji.
- **Cilium** — rozwiązanie sieciowe i bezpieczeństwa oparte m.in. na eBPF, może realizować część funkcji service mesh.
- **Contour** — Ingress Controller oparty na Envoy. **MetalLB** — LoadBalancer dla bare metal. **Calico** — plugin sieciowy i egzekwowanie NetworkPolicy.

### Wzorce aplikacyjne

- **Circuit breaker** — po serii błędów czasowo przestaje wysyłać żądania do niedostępnej usługi, ograniczając kaskadowe awarie.
- **Saga** — koordynuje transakcję rozproszoną przez lokalne transakcje i działania kompensujące; kompensacja nie zawsze jest pełnym rollbackiem.
- **Event sourcing** — stan domeny odtwarzany jest z sekwencji zdarzeń.
- **Serverless** — platforma zarządza infrastrukturą, a zasoby mogą skalować się automatycznie lub być rozliczane według użycia; serwery nadal istnieją.
- **gVisor** — sandbox kontenerów implementujący część interfejsu syscall w userspace; przykładowy runtime: `runsc`.

## 9. Manifesty i kubectl

### Budowa manifestu

Typowe pola obiektu to `apiVersion`, `kind`, `metadata`, `spec`; nie każdy obiekt używa identycznego `spec`. `status` jest zwykle aktualizowany przez Kubernetes. Separator `---` rozdziela obiekty w jednym YAML.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx
  labels:
    app: nginx
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
        - name: nginx
          image: nginx:1.25
          ports:
            - containerPort: 80
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
```

Selektor Deploymentu musi pasować do labeli szablonu Poda. `containerPort` dokumentuje port kontenera, ale sam nie publikuje go poza Podem.

### Przydatne polecenia

```bash
kubectl get pods -o wide
kubectl get deployments,services
kubectl get namespaces
kubectl get pods --field-selector=status.phase=Running
kubectl get pods -l app=nginx
kubectl describe pod <pod>
kubectl logs <pod> -c <container>
kubectl logs deployment/<deployment> --follow --tail=50
kubectl apply -f resources.yaml
kubectl delete -f resources.yaml
kubectl config get-contexts
kubectl config set-context --current --namespace=<namespace>
```

- `kubectl apply -f` stosuje deklarację z pliku i jest typowym sposobem aktualizacji.
- `kubectl describe` pokazuje szczegóły i zdarzenia pomocne w diagnostyce.
- `kubectl logs` domyślnie pokazuje logi jednego kontenera; w Podzie wielokontenerowym użyj `-c`.
- `kubectl proxy` tworzy lokalny proxy do API — nie mylić z `kube-proxy`.

## 10. Szybkie porównania

### Deployment, ReplicaSet, StatefulSet

| Cecha               | Deployment                    | ReplicaSet                         | StatefulSet                                  |
|---------------------|-------------------------------|------------------------------------|----------------------------------------------|
| Rola                | Wdrożenia i aktualizacje      | Utrzymanie liczby replik           | Stabilna tożsamość/storage                   |
| Typowa hierarchia   | Deployment → ReplicaSet → Pod | Zwykle zarządzany przez Deployment | StatefulSet → Pod                            |
| Nazwy Podów         | Zmienne                       | Zmienne                            | Stabilne, np. `db-0`                         |
| Storage per replika | Nie jest automatyczny         | Nie jest automatyczny              | Możliwy przez `volumeClaimTemplates`         |
| Przykłady           | API, frontend                 | Kontroler niższego poziomu         | Baza/klaster wymagający stabilnej tożsamości |

### Bezpieczeństwo i różnice

- **AAA:** Authentication (uwierzytelnianie), Authorization (autoryzacja), Accounting/Auditing (rozliczanie/audyt).
- **4C:** Cloud → Cluster → Container → Code — warstwy, na których należy rozważać bezpieczeństwo.
- **Service vs Ingress:** Service zapewnia stabilny dostęp do backendów; Ingress opisuje routing HTTP/HTTPS i wymaga kontrolera.
- **Affinity vs toleration:** affinity wpływa na wybór miejsca; toleration jedynie dopuszcza Pod na węźle z pasującym taintem.
- **HPA vs VPA:** liczba Podów vs zasoby przypisane kontenerom.
- **PDB vs probe:** dobrowolne zakłócenia vs zdrowie/gotowość kontenera.
- **PV vs PVC vs StorageClass:** zasób storage vs żądanie vs opis/provisioner.
- **kube-proxy vs `kubectl proxy`:** reguły Service na węzłach vs lokalny proxy do API.

## 11. Pojęcia uzupełniające

- **CNCF Project Maturity:** Sandbox, Incubating, Graduated — poziomy dojrzałości projektów CNCF, nie wersje Kubernetes.
- **CNCF governance:** Governing Board zajmuje się sprawami organizacyjnymi/biznesowymi, Technical Oversight Committee kierunkiem technicznym. Kubernetes ma własną strukturę zarządzania, w tym Steering Committee.
- **Kubernetes SIG** (*Special Interest Group*) — społeczność skupiona na obszarze projektu, np. SIG Node, SIG Network, SIG Storage, SIG Apps.
- **Wiele schedulerów** może być przydatnych dla specjalnych polityk; scheduler profiles pozwalają konfigurować różne zachowania w jednej instancji.

### Do sprawdzenia

- Zachowane pytanie: „Czy `name` mogło być użyte?” — brakuje kontekstu oryginalnego zadania, więc nie da się rozstrzygnąć, czy chodzi o nazwę obiektu, label czy selector. `metadata.name` identyfikuje obiekt, natomiast Service i kontrolery wybierają Pody przede wszystkim po labelach.
- Materiał do ponownego przejrzenia: https://www.facebook.com/reel/2222437985219825
