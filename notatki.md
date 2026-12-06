# KCNA — Kubernetes and Cloud Native Associate

Notatki dopasowane do aktualnego zakresu egzaminu KCNA. Oficjalny program dzieli egzamin na cztery domeny: Kubernetes Fundamentals (44%), Container Orchestration (28%), Cloud Native Application Delivery (16%) i Cloud Native Architecture (12%). Egzamin jest online, nadzorowany, wielokrotnego wyboru i trwa 90 minut.

Oficjalny curriculum podaje domeny i kompetencje, nie zamkniętą listę możliwych pytań. Poniższe notatki rozwijają te kompetencje w podstawowy materiał do nauki; skup się na rozumieniu pojęć, różnic i zależności, nie na zapamiętywaniu każdego szczegółu implementacji.

## Spis treści

1. [Kubernetes Fundamentals — 44%](#1-kubernetes-fundamentals--44)
2. [Container Orchestration — 28%](#2-container-orchestration--28)
3. [Cloud Native Application Delivery — 16%](#3-cloud-native-application-delivery--16)
4. [Cloud Native Architecture — 12%](#4-cloud-native-architecture--12)
5. [Szybka ściąga kubectl](#5-szybka-ściąga-kubectl)

Źródła zakresu: [KCNA — Linux Foundation](https://training.linuxfoundation.org/certification/kubernetes-cloud-native-associate/), [zmiany w programie KCNA](https://training.linuxfoundation.org/kcna-program-changes/) i [CNCF Curriculum](https://github.com/cncf/curriculum/blob/main/KCNA_Curriculum.pdf).

| Domena | Waga | Oficjalne kompetencje |
|---|---:|---|
| Kubernetes Fundamentals | 44% | Kubernetes Core Concepts, Administration, Scheduling, Containerization |
| Container Orchestration | 28% | Networking, Security, Troubleshooting, Storage |
| Cloud Native Application Delivery | 16% | Application Delivery, Debugging |
| Cloud Native Architecture | 12% | Observability, Cloud Native Ecosystem and Principles, Cloud Native Community and Collaboration |

## 1. Kubernetes Fundamentals — 44%

### Podstawowe pojęcia i architektura

- **Kubernetes** — platforma orkiestracji kontenerów. Użytkownik deklaruje stan, a kontrolery próbują uzgodnić go ze stanem klastra.
- **Docker i Kubernetes** nie są zamiennikami: Docker jest kojarzony z budowaniem/uruchamianiem kontenerów, Kubernetes zaś orkiestruje aplikacje kontenerowe w klastrze. Kubernetes może uruchamiać obrazy OCI bez Docker Engine.
- **Klaster** składa się z control plane i węzłów roboczych. **Pod** jest najmniejszą jednostką uruchamianą przez Kubernetes; zwykle zawiera jeden kontener aplikacji, czasem kilka współpracujących.
- **Control plane:** `kube-apiserver` udostępnia Kubernetes API i jest punktem dostępu dla komponentów; `etcd` przechowuje stan; `kube-scheduler` wybiera węzeł dla nowego Poda; `kube-controller-manager` uruchamia kontrolery, np. Deployment, ReplicaSet, Node, Job, Namespace i ServiceAccount.
- Kontrolery obserwują obiekty przez API Server i porównują stan zadeklarowany z rzeczywistym. Gdy są różne, podejmują działania, by je uzgodnić (pętla reconciliation).
- **Węzeł:** `kubelet` nadzoruje Pody na węźle; runtime (np. `containerd` lub `CRI-O`) uruchamia kontenery przez CRI. `kube-proxy` typowo realizuje przekazywanie ruchu Service; zależy od implementacji sieci.
- **cloud-controller-manager** zawiera integracje specyficzne dla providera chmury, np. cykl życia węzłów, trasy lub load balancery; w lokalnym/bare-metal klastrze może go nie być.
- **CoreDNS** jest częstym dodatkiem klastra zapewniającym DNS dla Service. Nie jest podstawowym komponentem control plane.
- Komponenty control plane i węzłów komunikują się przez Kubernetes API. Kubelet obserwuje przypisane mu Pody i dba o ich uruchomienie; scheduler nie przenosi już działającego Poda na inny węzeł.
- API Server obsługuje uwierzytelnienie, autoryzację i admission, a następnie zapisuje zaakceptowane zmiany stanu. `kubectl` jest klientem API; użytkownicy i komponenty nie modyfikują bezpośrednio etcd.

### Obiekty i workloady

- Typowy obiekt Kubernetes ma `apiVersion`, `kind`, `metadata` i `spec`; `status` opisuje stan obserwowany przez system. YAML może zawierać wiele obiektów rozdzielonych `---`.
- **Namespace** grupuje zasoby i zakres nazw; nie jest samodzielną granicą bezpieczeństwa. `Node`, `Namespace` i `PersistentVolume` są klastrowe; `Pod`, `Service` i `Deployment` są namespaced.
- **Labels** opisują obiekty, a **selectors** wybierają je po labelach. **Annotations** przechowują dodatkowe metadane i nie służą do selekcji.
- **Deployment** zarządza ReplicaSetami i wdrożeniem bezstanowych replik; **ReplicaSet** utrzymuje liczbę Podów. **StatefulSet** zapewnia stabilne nazwy/tożsamość i może tworzyć PVC dla każdej repliki. **DaemonSet** uruchamia Poda na wybranych węzłach. **Job** wykonuje zadanie do ukończenia, a **CronJob** tworzy Job według harmonogramu.
- **ConfigMap** przechowuje konfigurację, a **Secret** dane poufne. Zmienne środowiskowe z ConfigMap/Secret nie aktualizują się w działającym procesie bez jego restartu.
- Relacja typowego workloadu: `Deployment → ReplicaSet → Pod`. Zwykle zarządza się Deploymentem, a nie tworzy ReplicaSet ręcznie.
- **Init container** kończy działanie przed kontenerami aplikacji. **Sidecar** to dodatkowy kontener Poda wspierający aplikację. Kontenery w jednym Podzie współdzielą adres IP i porty; mogą współdzielić wolumen.
- Kontenery w Podzie są zawsze planowane razem na jednym węźle, współdzielą przestrzeń sieciową (mogą komunikować się przez `localhost`) i mogą korzystać ze wspólnych wolumenów.
- Zasoby mają `metadata` (nazwa, namespace, labels), `spec` (stan żądany) i zwykle `status` (stan obserwowany). Nazwy muszą być unikalne w swoim zakresie; `apiVersion` i `kind` określają typ zasobu i wersję API.
- Selector Service zwykle wybiera Pody po labelach. Label nie jest tym samym co nazwa obiektu ani annotation.

### Kontenery i obrazy

- **Obraz** jest szablonem tylko do odczytu, a **kontener** uruchomioną instancją obrazu. Obrazy są przechowywane w rejestrach (registries); tag jest zmienny, digest jednoznacznie wskazuje zawartość.
- Obrazy składają się z warstw, co pozwala współdzielić część danych między obrazami. Typowy cykl to zbudowanie obrazu, oznaczenie tagiem, wysłanie do registry i pobranie przez węzeł.
- Węzeł pobiera obraz z rejestru zgodnie z `imagePullPolicy` i uruchamia go przez runtime. `imagePullSecrets` mogą udostępniać dane do prywatnego registry. Błędny tag, brak dostępu lub brak obrazu prowadzą zwykle do `ImagePullBackOff`.
- Kubernetes używa **CRI** do komunikacji z runtime; Docker Engine nie jest wymagany na węzłach (dockershim został usunięty z Kubernetes). **OCI** definiuje standardy obrazów i runtime’ów kontenerowych.
- Kontener współdzieli jądro systemu hosta, w przeciwieństwie do pełnej maszyny wirtualnej. Runtime izoluje procesy, ale nie jest to to samo co osobny system operacyjny dla każdego kontenera.

### Administracja i planowanie

- `kubectl` komunikuje się z API Serverem zgodnie z bieżącym kontekstem w kubeconfig. Sprawdź kontekst i namespace przed zmianami.
- **kubeconfig** przechowuje informacje o klastrach, użytkownikach i kontekstach. Kontekst łączy klaster, użytkownika i opcjonalny domyślny namespace.
- Najważniejsze operacje: `get` (lista/stan), `describe` (szczegóły i Events), `apply` (zastosowanie manifestu), `delete` (usunięcie), `logs` (logi kontenera), `exec` (polecenie w kontenerze). `kubectl explain` pomaga poznać pola zasobu.
- **Deklaratywnie** opisuje się pożądany stan w manifeście i stosuje `kubectl apply`; **imperatywnie** wydaje się bezpośrednie polecenie zmiany. Deklaratywne manifesty są łatwiejsze do wersjonowania i powtarzania.
- `apiVersion`, `kind`, `metadata` i `spec` to typowe pola manifestu. `kubectl get -o yaml` pokazuje definicję obiektu, a `kubectl diff -f` może pokazać planowane różnice.
- **ResourceQuota** ustala łączne limity zasobów dla Namespace, a **LimitRange** może określać wartości domyślne oraz minimalne/maksymalne dla pojedynczych zasobów.
- Węzeł można oznaczyć jako niedostępny do nowych Podów (`cordon`), opróżnić z Podów (`drain`) i ponownie dopuścić do planowania (`uncordon`). To operacje administracyjne, które należy rozumieć w kontekście konserwacji węzła.
- **Requests** określają zasoby potrzebne Podowi i wpływają na decyzję schedulera; **limits** ograniczają zużycie. Brak dostępnych zasobów może pozostawić Pod w stanie `Pending`.
- Scheduler wybiera węzeł dla Poda, który nie ma jeszcze przypisanego węzła; bierze pod uwagę dostępne zasoby i wymagania/ograniczenia Poda. `Pending` nie oznacza zawsze braku CPU/RAM — przyczyną może być też selector, taint lub PVC.
- `nodeSelector` i node affinity wybierają węzły na podstawie labeli. Pod affinity/anti-affinity wpływa na rozmieszczenie względem innych Podów.
- **Taint** odpycha Pody, a pasująca **toleration** pozwala Podowi działać na takim węźle; toleration sama nie wymusza wyboru węzła.
- **Liveness probe** może doprowadzić do restartu kontenera, **readiness probe** decyduje o przyjmowaniu ruchu, a **startup probe** daje aplikacji czas na start.
- Readiness nie restartuje kontenera. Błędnie skonfigurowana liveness może powodować niepotrzebne restarty; startup probe opóźnia wykonywanie pozostałych probes podczas startu.

### Minimalny przykład wdrożenia

Deployment tworzy Pody, a Service daje im stabilny adres. Selector Service i selector Deploymentu muszą pasować do labeli szablonu Poda.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
          ports:
            - containerPort: 80
---
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
    - port: 80
      targetPort: 80
  type: ClusterIP
```

- `containerPort` opisuje port aplikacji w kontenerze, ale sam nie udostępnia go poza Podem. Dostęp zapewnia np. Service.
- Deployment `spec.selector.matchLabels` musi pasować do `spec.template.metadata.labels`; inaczej obiekt zostanie odrzucony lub nie będzie zarządzał oczekiwanymi Podami.

## 2. Container Orchestration — 28%

### Sieć

- Każdy Pod ma własny adres IP; komunikacja Pod–Pod odbywa się bez NAT w modelu sieciowym Kubernetes (szczegóły zależą od pluginu CNI).
- **Service** daje stabilny adres/nazwę zestawowi Podów wybranych labelami. Endpointy Service są reprezentowane przez EndpointSlice.
- Service abstrahuje zmienne adresy Podów i kieruje ruch do gotowych endpointów; typowy Service rozkłada ruch między dopasowane Pody. Stabilny adres jest wirtualnym IP dla `ClusterIP`/większości Service, a nazwa DNS zapewnia stabilne odkrywanie usługi.
- `ClusterIP` udostępnia Service wewnątrz klastra; `NodePort` otwiera port na węzłach; `LoadBalancer` korzysta z integracji środowiska; `ExternalName` mapuje nazwę DNS na nazwę zewnętrzną. Headless Service (`clusterIP: None`) nie ma wirtualnego IP i może publikować adresy endpointów w DNS.
- `port` jest portem Service, a `targetPort` portem kontenera, do którego Service kieruje ruch.
- **CoreDNS** zapewnia DNS w klastrze, m.in. nazwy Service. **Ingress** opisuje routing HTTP/HTTPS i wymaga kontrolera; **Gateway API** jest nowszym API routingu, również wymagającym implementacji.
- **CNI** zapewnia sieć Podów. **NetworkPolicy** ogranicza ruch do/z wybranych Podów, ale działa tylko wtedy, gdy plugin sieciowy ją egzekwuje.
- Ruch w klastrze obejmuje komunikację Pod–Pod, Pod–Service i z/do świata zewnętrznego. Service odszukuje endpointy po selectorze; sam obiekt Service nie uruchamia aplikacji.
- **DNS Service** ma zwykle postać `<service>.<namespace>.svc.cluster.local`; w tym samym namespace często wystarczy sama nazwa Service. Pod może też rozwiązywać nazwy zewnętrzne przez DNS.
- `ClusterIP` jest domyślnym typem Service; `NodePort` udostępnia port na węzłach, a `LoadBalancer` zwykle prosi providera o zewnętrzny load balancer. `ExternalName` tworzy alias DNS, nie proxy.
- `Ingress` opisuje reguły HTTP/HTTPS (np. host i ścieżkę), ale sam nie obsługuje ruchu — potrzebny jest Ingress Controller. Gateway API rozdziela role konfiguracji routingu i wymaga implementacji kontrolera.
- **NetworkPolicy** może definiować reguły ingress i egress wybierając Pody i opcjonalnie porty. Polityki są additive; ich egzekwowanie zależy od CNI.
- Rozróżniaj **CNI** (sieć Podów), **CRI** (runtime kontenerów) i **CSI** (storage). To interfejsy rozszerzeń Kubernetes, a nie pojedyncze produkty.

### Bezpieczeństwo

- **Authentication** ustala tożsamość klienta, **authorization** sprawdza uprawnienia, a **admission** może żądanie odrzucić lub zmodyfikować przed zapisem.
- **RBAC:** `Role`/`ClusterRole` definiują uprawnienia; `RoleBinding`/`ClusterRoleBinding` przypisują je użytkownikom, grupom lub ServiceAccountom. Stosuj zasadę najmniejszych uprawnień.
- `Role` i `RoleBinding` obowiązują w namespace; `ClusterRole` i `ClusterRoleBinding` mogą nadawać uprawnienia w całym klastrze. Sam `Role` nie nadaje uprawnień — potrzebne jest binding.
- Kubernetes rozpoznaje m.in. użytkowników, grupy i ServiceAccounty. **Authentication ≠ authorization**: poprawne uwierzytelnienie nie oznacza automatycznie uprawnień do operacji.
- **ServiceAccount** to tożsamość używana przez proces w Podzie do komunikacji z API. **SecurityContext** pozwala ustawić m.in. UID, capabilities i eskalację uprawnień; ograniczaj uprawnienia kontenerów.
- **Secret** zawiera dane poufne, ale kodowanie base64 nie jest szyfrowaniem. Dostęp do Secretów ogranicz przez RBAC; szyfrowanie danych w etcd zależy od konfiguracji.
- **Pod Security Standards** opisują poziomy polityk bezpieczeństwa Podów: `Privileged`, `Baseline` i `Restricted` (od najmniej do najbardziej restrykcyjnego).
- SecurityContext może m.in. ustawić `runAsNonRoot`, `runAsUser`, `readOnlyRootFilesystem`, capabilities i `allowPrivilegeEscalation`. Celem jest ograniczenie uprawnień procesu w kontenerze.
- Dobre praktyki: minimalne uprawnienia RBAC, obrazy z zaufanych źródeł, nieprzechowywanie sekretów w obrazach/manifestach jawnych, ograniczanie ruchu NetworkPolicy i unikanie uprzywilejowanych kontenerów. Bezpieczeństwo łańcucha dostaw obejmuje m.in. skanowanie i weryfikację obrazów.
- **ResourceQuota** ogranicza łączne zużycie zasobów Namespace, a **LimitRange** może ustalać wartości domyślne lub dopuszczalne dla kontenerów. Nie zastępują one uprawnień RBAC.

### Troubleshooting i debugging

- Zacznij od `kubectl get` i `kubectl describe`; sprawdzaj `Events`, stan Poda, selektory, konfigurację, zasoby i probe. Potem sprawdź logi, a w razie potrzeby proces w kontenerze.
- **`Pending`** — sprawdź Events, requests, ograniczenia schedulera, taints/tolerations i dostępność PVC.
- **`ErrImagePull` / `ImagePullBackOff`** — sprawdź nazwę/tag obrazu, dostęp do registry i dane uwierzytelniające.
- **`CrashLoopBackOff`** — kontener wielokrotnie kończy działanie i jest restartowany z rosnącym opóźnieniem; sprawdź logi bieżącego i poprzedniego kontenera, komendę startową, konfigurację oraz probes.
- **Service bez endpointów / niedostępna aplikacja** — sprawdź `spec.selector`, labele Podów, readiness, port Service i `targetPort`.
- **Problem z DNS** — sprawdź nazwę Service, namespace i stan CoreDNS. **Node `NotReady`** — sprawdź `describe node` i zdarzenia.
- Fazy Poda to `Pending`, `Running`, `Succeeded`, `Failed` i `Unknown`. `Running` oznacza, że Pod został przypisany do węzła i przynajmniej jeden kontener działa lub startuje; nie gwarantuje gotowości do obsługi ruchu. `Ready` jest warunkiem gotowości, a nie fazą Poda.
- `Ready` wskazuje gotowość; Service zwykle nie kieruje ruchu do niegotowego endpointu. Stan kontenera (`Waiting`, `Running`, `Terminated`) różni się od fazy całego Poda.
- **`OOMKilled`** oznacza zakończenie procesu z powodu limitu pamięci; sprawdź zużycie, limity i zdarzenia.
- Gdy kontener już się zakończył, `kubectl logs --previous` pokazuje logi poprzedniej instancji. `kubectl exec` wymaga działającego kontenera i polecenia obecnego w obrazie.
- `kubectl get events` pokazuje zdarzenia diagnostyczne; `kubectl describe pod/node` zawiera szczegóły i część zdarzeń. `kubectl top` pokazuje bieżące zużycie zasobów, jeśli działa Metrics Server.
- Przy debugowaniu sprawdzaj kolejno: czy obiekt istnieje, czy Pod jest zaplanowany i gotowy, czy obraz/konfiguracja są poprawne, czy Service wybiera endpointy i czy DNS/sieć pozwalają dotrzeć do celu.

### Storage

- **Volume** udostępnia dane kontenerowi. `emptyDir` jest tymczasowy: znika po usunięciu Poda.
- Wolumen może być tymczasowy, sieciowy lub oparty o storage dostawcy. ConfigMap/Secret mogą być montowane jako pliki; `emptyDir` jest współdzielony przez kontenery Poda i usuwany wraz z Podem.
- **PersistentVolume (PV)** to zasób storage, **PersistentVolumeClaim (PVC)** to żądanie storage używane przez Pod, a **StorageClass** opisuje sposób dynamicznego provisioningu.
- PVC dopasowuje się do PV (lub uruchamia dynamiczne utworzenie PV przez StorageClass); Pod odwołuje się do PVC, a nie bezpośrednio do dostawcy storage.
- **Access modes**: `ReadWriteOnce` (zapis z jednego węzła), `ReadOnlyMany` (odczyt z wielu) i `ReadWriteMany` (zapis z wielu). Obsługa zależy od sterownika/storage; nie są blokadą aplikacyjną ani gwarancją poprawności współbieżnego zapisu.
- Polityka reclaim PV określa zachowanie po zwolnieniu claimu (np. zachowanie albo usunięcie danych zależnie od providera i konfiguracji). Samo usunięcie Poda zwykle nie usuwa PVC.
- **CSI** to interfejs pluginów storage. StatefulSet może tworzyć osobny PVC dla każdej repliki przez `volumeClaimTemplates`.

## 3. Cloud Native Application Delivery — 16%

- **CI (Continuous Integration)** automatyzuje integrację zmian, testy i często budowę artefaktu/obrazu. **CD (Continuous Delivery/Deployment)** automatyzuje przygotowanie lub wdrożenie zmian. Typowy przepływ: kod → testy i obraz → registry → wdrożenie.
- Obraz jest niezmiennym artefaktem wdrożenia: zbuduj go raz, oznacz wersją, wyślij do **container registry** i używaj w kolejnych środowiskach. Konfigurację środowiskową podawaj osobno, np. przez ConfigMap/Secret.
- **GitOps** przechowuje deklarowany stan w Git; kontroler (np. Argo CD lub Flux) porównuje stan repozytorium ze stanem klastra i uzgadnia różnice. CI zwykle buduje/testuje, a kontroler GitOps wdraża deklarację.
- **Helm** pakuje aplikacje w **charty**: szablony, wartości i metadane. `values` pozwalają dostosować instalację, a wdrożona instancja chartu to release.
- **Kustomize** dostosowuje bazowe manifesty przez nakładki (`overlays`) bez szablonowania; można użyć go samodzielnie lub z `kubectl apply -k`.
- **Rolling update** stopniowo wymienia Pody; **Recreate** najpierw usuwa stare repliki, potem tworzy nowe. **Blue/green** utrzymuje dwa środowiska i przełącza ruch; **canary** kieruje część ruchu do nowej wersji przed pełnym wdrożeniem.
- Deployment przechowuje historię rewizji. `kubectl rollout status` śledzi postęp, `history` pokazuje rewizje, a `undo` przywraca wcześniejszą.
- Przy błędzie dostarczania sprawdź status rollout, Events, konfigurację manifestów, obraz i logi Podów. Rozróżnij błąd budowania/testów od błędu wdrożenia lub działania aplikacji.
- Debugowanie może dotyczyć błędu kompilacji/testu, nieudanego budowania lub pobrania obrazu, błędnego manifestu, nieudanego rollout albo błędu działającej aplikacji — diagnozuj właściwy etap pipeline’u.

## 4. Cloud Native Architecture — 12%

### Zasady i ekosystem

- **Cloud native** oznacza projektowanie i uruchamianie aplikacji z wykorzystaniem automatyzacji, kontenerów, deklaratywnego zarządzania, odporności, przenośności i elastycznego skalowania. Celem jest sprawne wdrażanie oraz utrzymanie aplikacji rozproszonych, nie samo uruchomienie ich w chmurze publicznej; zależność od usług konkretnego providera może ograniczać przenośność.
- Aplikacje cloud native mogą działać w chmurze publicznej, prywatnej lub hybrydowej. Kontenery i otwarte interfejsy wspierają przenośność, ale zależność od usług konkretnego providera może ją ograniczać.
- **Monolit** to aplikacja rozwijana i wdrażana jako jedna całość; początkowo bywa prostszy, ale jego części trudniej niezależnie skalować i wydawać. **Mikroserwisy** to luźno powiązane usługi rozwijane i wdrażane niezależnie; ułatwiają niezależne skalowanie, ale zwiększają złożoność komunikacji, obserwowalności i obsługi awarii. Nie każda aplikacja musi być mikroserwisowa.
- **DevOps** to kultura współpracy zespołów development i operations, wspierająca automatyzację, krótkie cykle dostarczania i szybką informację zwrotną.
- Zasady 12-Factor App obejmują m.in. konfigurację poza kodem, bezstanowe procesy, rozdzielenie etapów build/release/run, skalowanie przez wiele procesów i traktowanie logów jako strumienia zdarzeń. To wskazówki projektowe aplikacji, nie wymagania Kubernetes.
- **Kontener** pakuje aplikację i zależności; **orkiestracja** automatyzuje uruchamianie, skalowanie i odtwarzanie kontenerów. **Serverless** ukrywa zarządzanie serwerami przed użytkownikiem; infrastruktura nadal istnieje i jest zarządzana przez platformę.
- **CNCF** (Cloud Native Computing Foundation) jest neutralnym domem wielu projektów cloud native, wspiera współpracę i rozwój otwartego ekosystemu. Kubernetes jest projektem CNCF, nie całością cloud native.
- Rozpoznawaj kategorie i przykłady projektów: orkiestracja (Kubernetes), runtime (containerd/CRI-O), sieć (CNI, Calico/Cilium), storage (CSI), metryki (Prometheus), logi (Fluentd/Fluent Bit), telemetria (OpenTelemetry), proxy/service mesh (Envoy, Istio/Linkerd), GitOps (Argo CD/Flux), RPC (gRPC).
- **Service mesh** zapewnia warstwę komunikacji między usługami, np. routing, mTLS, retry i telemetrię. Typowo rozróżnia się control plane (konfiguracja/polityki) i data plane (przekazywanie ruchu, często proxy).
- Projekty open source rozwijają się dzięki współpracy użytkowników i kontrybutorów. CNCF stosuje poziomy dojrzałości (Sandbox, Incubating, Graduated); to nie są wersje Kubernetes ani ocena bezpieczeństwa.
- CNCF jest częścią Linux Foundation i działa jako neutralna przestrzeń współpracy firm, użytkowników i kontrybutorów. Governance obejmuje decyzje organizacyjne i techniczne; projekty mają własne procesy utrzymania.
- **SIG** (Special Interest Group) skupia społeczność wokół obszaru projektu Kubernetes. W projektach open source uczestnicy mogą używać, zgłaszać błędy, proponować zmiany i współtworzyć kod/dokumentację zgodnie z procesem projektu.

### Observability

- **Metrics** to wartości liczbowe w czasie (np. „ile?” i „jak szybko?”), **logs** opisują zdarzenia, a **traces** pokazują drogę żądania przez usługi. Razem pomagają zrozumieć stan systemu; **alerting** powiadamia o przekroczeniu warunku.
- **Prometheus** zbiera/przechowuje metryki; **Grafana** służy do dashboardów i wizualizacji; **Fluentd/Fluent Bit** mogą zbierać logi; **OpenTelemetry** dostarcza standardy i narzędzia telemetryczne; **Jaeger** jest przykładem backendu śledzenia.
- **Metrics Server** udostępnia podstawowe metryki zasobów Kubernetes, np. CPU/pamięć dla HPA; nie jest pełnym systemem przechowywania i analizy historycznych metryk jak Prometheus.
- **HPA** skaluje liczbę replik na podstawie metryk. **VPA** rekomenduje lub dostosowuje zasoby kontenerów, a **Cluster Autoscaler** dodaje/usuwa węzły zależnie od potrzeb. To różne poziomy autoskalowania; nie każdy klaster ma wszystkie te dodatki.
- **Observability** to możliwość wnioskowania o stanie systemu na podstawie telemetrii (metryk, logów i śladów); monitorowanie i alerty pomagają wykrywać problemy, ale nie zastępują diagnostyki.

## 5. Szybka ściąga kubectl

```bash
kubectl config get-contexts
kubectl config set-context --current --namespace=<namespace>
kubectl api-versions
kubectl api-resources
kubectl create deployment web --image=nginx
kubectl expose deployment web --port=80 --target-port=80
kubectl get nodes
kubectl get pods -A -o wide
kubectl get deployments,services
kubectl get events -A --sort-by=.metadata.creationTimestamp
kubectl describe pod <pod>
kubectl logs <pod> -c <container>
kubectl logs <pod> -c <container> --previous
kubectl exec -it <pod> -c <container> -- sh
kubectl get services,endpointslices
kubectl scale deployment/web --replicas=3
kubectl rollout status deployment/<name>
kubectl rollout history deployment/<name>
kubectl rollout undo deployment/<name>
kubectl apply -f manifest.yaml
kubectl delete -f manifest.yaml
```

- Użyj `-n <namespace>` do wskazania namespace; `-A` wyświetla zasoby ze wszystkich namespace.
- `kubectl api-versions` wyświetla wersje grup API obsługiwane przez klaster; `kubectl api-resources` pokazuje typy zasobów, ich grupy, aliasy i informację, czy są namespaced.
- `kubectl top nodes` i `kubectl top pods` wymagają źródła metryk, zwykle Metrics Server.
- `kubectl apply -f` stosuje deklarację z manifestu. `kubectl describe`, Events i logs to podstawowe narzędzia diagnostyczne.
- `kubectl create deployment` tworzy Deployment, `expose` tworzy Service, a `scale` zmienia liczbę replik. Te same zasoby można opisać deklaratywnie w YAML.
