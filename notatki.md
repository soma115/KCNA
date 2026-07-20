CNCF - Cloud Native Computing Foundation

K&CNA - Kubernetes and Cloud Native Associate

Docker - Pozwala na lepsze wykorzystanie zasobów.

Monolitic - Jedna wielka aplikacja, wiele usług w jednym.

Microservices - Isolated and stateless, można podmieniać.

Kubernetes - Deployment, scaling and management of containerized applications.

In-Tree - Wbudowane w kod Kubernetes

Out-Of-Tree - Zewnętrzne wtyczki

Endpoints - Lista adresów IP i portów, do których Service kieruje ruch. Service > XXXXXX > Pods. Slices = 100 pods.

Dystrybucje K8s - minikube, k3s, k3d, kind, microk8s

Managed Kubernetes Providers - GKE (Google), EKS (Amazon), AKS (Azure), IBM Cloud Kubernetes Service, Oracle Container Engine for Kubernetes, DOKS (DigitalOcean), CIVO (tani)

Management Layers - Centralne zarządzanie wieloma klustrami. Red Hat OpenShift, Weave Kubernetes Platform, Rafay, VMWare Tanzu, Azure Arc (multi-cluster management), Google Anthos (multi-cloud management), Platform9, Rancher Kubernetes Engine (RKE)

CNCF Certified Kubernetes Distribution - dystrybucja Kubernetes, która przeszła testy zgodności prowadzone przez Cloud Native Computing Foundation (CNCF) i zachowuje zgodność ze standardowym Kubernetes.

Container Runtime Interface (CRI) - Standard interfejsu, który umożliwia kubeletowi komunikację z różnymi runtime'ami kontenerów w jednolity sposób. API Server > kubelet > XXX > xxxxx xxxxx (containerd / XXX-O) > Containers. Dzięki XXX Kubernetes jest niezależny od konkretnego runtime.

## Kuberntes Services

ClusterIP - wirtualny, wewnętrzny adres IP przypisany do Service, który umożliwia komunikację z grupą Podów wyłącznie z poziomu klastra Kubernetes.

Headless — wysyła ruch do jednego specyficznego IP/Pod np. db-0, db-1. Używany z StatefulSet.

NodePort - Exposes service on each Node's IP at a static port. Umożliwia dostęp do usługi z zewnątrz klastra przez adres IP węzła i port.

LoadBalancer - Exposes service externally using cloud provider's load balancer. Umożliwia dostęp do usługi z zewnątrz klastra przez adres IP węzła i port.

ExternalName - Maps a service to a DNS name, not using a selector.

### Traffic Policies

External Traffic Policy: Cluster - route external traffic to all ready Endpoint
External Traffic Policy: Local - only route to local ready Endpoint
Internal Traffic Policy: Cluster - route internal traffic to all ready Endpoint
Internal Traffic Policy: Local - only route to local ready Endpoint

|              | External Traffic Policy                  | Internal Traffic Policy                            |
|--------------|------------------------------------------|----------------------------------------------------|
| Źródło ruchu | spoza klastra                            | z klastra (z Podów)                                |
| `Cluster`    | może kierować do Podów na dowolnym Node  | może kierować do Podów na dowolnym Node            |
| `Local`      | tylko lokalne Pody; zachowuje IP klienta | tylko lokalne Pody; ogranicza ruch między Node'ami |



## Components

Annotations - arbitrary, non-identifying metadata

API Server - Control Plane. Endpoint dla zapytań (kubectl, HTTP requests) do cluster. Implementacja: kube-apiserver. Wszystko musi iść przez niego. Dostęp przez UI, API, CLI (kubectl).

Cluster - Grupa node'ów

Cloud Controller Manager - Integruje cluster z dostawcą chmury (AWS, Azure, GCP)

ConfigMap - Konfiguracja środowiska jako key-value pairs, non-confidential. Wszystko związane z aplikcają: zmienne, pvc, Deployment, Service, IngressRoute.

Controller Manager - Brain, zarządza stanem clustera


### Deployment vs Deployment Controller

Deployment - obiekt API Kubernetes, który deklaratywnie opisuje pożądany stan aplikacji bezstanowej, zarządza wersjami jej wdrożenia oraz utrzymuje określoną liczbę identycznych replik Podów poprzez tworzenie i kontrolowanie ReplicaSetów. Blueprint/Template for pods. Nazwa poda, image, secrets, resources, volumeMounts, pvc, ports, livenessProbe, replicas.

Deployment Controller - komponent Kubernetes działający w ramach kube-controller-manager, który obserwuje obiekty Deployment i doprowadza rzeczywisty stan klastra do stanu zadeklarowanego w Deployment. Może być zastąpiony przez: ArgoCD, FluxCD, JenkinsX. Deployment > Flux > ReplicaSet > Pod

Deployment Controller wykonuje polecenia zapisane w Deployment.
|                 | Deployment                     | Deployment Controller       |
| --------------- | ------------------------------ | --------------------------- |
| Czym jest?      | Obiekt Kubernetes (dane w API) | Proces kontrolujący         |
| Gdzie istnieje? | w `etcd` przez API Server      | w `kube-controller-manager` |
| Kto go tworzy?  | użytkownik / Helm / GitOps     | jest częścią Kubernetes     |
| Rola            | deklaruje stan                 | realizuje stan              |

----


Ingress - Endpoint dla zewnętrznych zapytań (load balancing, networking)

Jobs and CronJobs - Uruchamiają zadania jednorazowe lub cykliczne.

Kubelet - Agent na control i worker node, który komunikuje się z API Serverem i dba o to, aby kontenery opisane w Podach były uruchomione i działały zgodnie z ich specyfikacją.

KubeCTL - CLI do zarządzania clusterem
https://kubernetes.io/docs/reference/generated/kubectl/kubectl-commands

Kube Proxy - Routing and Filtering rules for Ingress (incomming). Kieruje ruch do podów. Kieruje ruchem. Implementuje to co jest zapisane w External Traffic Policy.

Node - VM. Worker lub Control Plane

Namespace - Izolacja zasobów. `kubectl get namespaces`. Są: cluster-wide objects, multi-namespace i single-namespace.

Network Policy - Firewall na poziomie namespace i podu, który decyduje, czy ruch między podami/namespace'ami jest dozwolony. Decyduje, kto może z kim rozmawiać.

Persistent Volume - Persistent storage for pods, local or remote

Persistent Volume Claim - Allows decoupling of storage and pod.

Pod - Najmniejsza jednostka w Kubernetes, zawiera jeden lub więcej containerów. Containers wewnątrz poda działają na localhost i komunikują się między sobą przez porty. Volume jest podłączony do poda więc wszystkie containers mogą z niego korzystać. `kubectl get pod -o wide`. Raczej nie używany samodzielnie, zamiast tego używam Deployment.

Scheduler - Stawia pody na workerach ale potem ich nie przenosi

Secret - Przechowuje passwords, tokens, keys. Per Namespace.

Selectors - mechanizm służący do wybierania obiektów na podstawie ich labels.

Label selector - po label
    ```yaml
    Pod:
    labels:
    app: nginx
    env: prod

    Service:
    spec:
    selector:
        app: nginx

Field selector - wybiera po wbudowanych polach obiektu, np. status.phase=Running

    `kubectl get pods --field-selector=status.phase=Running`

Node selector - wybiera po node
    ```yaml
    spec:
      nodeSelector:
        disktype: ssd

Service - Obiekt API Kubernetes, który zapewnia stabilny punkt dostępu do dynamicznie zmieniającego się zbioru Podów. Definiowany za pomocą selektora etykiet (selector). Jest abstrakcją sieciową, która udostępnia stały adres IP, nazwę DNS, port i load balancing dla grupy Podów, niezależnie od tego, jakie adresy IP mają te Pody i ile ich aktualnie działa.

### ReplicaSet i StatefulSet

ReplicaSet - Stateless. Nie ma stanu, można uruchomić wiele kopii. Ensures a specified number of pod replica pods are running on Worker Node. Deployment > ReplicaSet > Pods

StatefulSet - Ma stan, np. baza danych. Dane muszą być wysysłane do konkretnego pod'a. Volume podłączony na sztywno. Uruchamiane po kolei i zatrzymywane w odwrotnej kolejności. StatefulSet > Pods.

|                     | Deployment       | StatefulSet            |
| ------------------- | ---------------- | ---------------------- |
| Zarządza przez      | ReplicaSet       | StatefulSet Controller |
| Typ aplikacji       | Stateless        | Stateful               |
| Nazwy Podów         | losowe           | stałe                  |
| Tożsamość instancji | brak             | jest                   |
| Typowy Service      | zwykły ClusterIP | często Headless        |
| Przykład            | nginx, API       | PostgreSQL, Kafka      |

---

## Manifest Files

`---` - rozdziela komponenty w jednym pliku.

`kubectl apply -f resources.yaml` - apply manifest file.

## Control Plane vs. Worker Nodes

### Control Plane Nodes - Zarządzany przez API za pomocą kubectl > Kubelet.

- API Server
- Kubelet
- Scheduler
- Controller Manager
- etcd

### Worker Nodes

Kierunek rozmowy dwukierunkowej:
- API Server
- Kubelet
- Container Runtime
- Pod > Container
albo
- API Server
- Proxy
- iptables
- Pod > Container

## Pod
