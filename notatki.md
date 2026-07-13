CNCF - Cloud Native Computing Foundation

K&CNA - Kubernetes and Cloud Native Associate

Docker - Pozwala na lepsze wykorzystanie zasobów.

Monolitic - Jedna wielka aplikacja, wiele usług w jednym.

Microservices - Isolated and stateless, można podmieniać.

Kubernetes - Deployment, scaling and management of containerized applications.

Kolejność uruchamiania - Deployment > ReplicaSet > Pod

In-Tree - wbudowane w kod Kubernetes, 

Out-Of-Tree - zewnętrzne wtyczki.

Endpoints - Lista adresów IP i portów, do których kierować ruch (np. do podów). Service > Endpoints > Pods.

## Components

API Server - Control Plane. Endpoint dla zapytań (kubectl, HTTP requests) do cluster. Implementacja: kube-apiserver. Wszystko musi iść przez API Server. Dostęp przez UI, API, CLI (kubectl).

Cluster - Grupa node'ów

Cloud Controller Manager - Integruje cluster z dostawcą chmury (AWS, Azure, GCP)

ConfigMap - Konfiguracja środowiska jako key-value pairs, non-confidential

Controller Manager - Brain, zarządza stanem clustera

Deployment (Controler) - Manages ReplicaSets i Pods, definuje ich porządany stan. Provides rolling updates. Blueprint/Template for pods. Domyślny może być zastąpiony przez: ArgoCD, FluxCD, JenkinsX. Deployment > Flux > ReplicaSet > Pod

Headless Service - Zwraca adresy IP wszystkich podów z ReplicaSet. Niezbędny żeby StatefulSet mógł działać poprawnie.

Ingress - Endpoint dla zewnętrznych zapytań (load balancing, networking)

Kubelet - Agent na worker node, który komunikuje się z API Serverem

KubeCTL - CLI do zarządzania clusterem

Kube Proxy - Routing and Filterind rules for Ingress (incomming). Kieruje ruch do podów. Kube Proxy kieruje ruchem, Network Policy decyduje, kto może z kim rozmawiać.

Node - VM. Worker lub Control Plane

Namespace - Izolacja zasobów. `kubectl get namespaces`. Są: cluster-wide objects, multi-namespace i single-namespace.

Network Policy - Firewall na poziomie namespace i podu, który decyduje, czy ruch między podami/namespace'ami jest dozwolony. Kube Proxy kieruje ruchem, Network Policy decyduje, kto może z kim rozmawiać.

Pod - Najmniejsza jednostka w Kubernetes, zawiera jeden lub więcej containerów. Containers wewnątrz poda działają na localhost i komunikują się między sobą przez porty. Volume jest podłączony do poda więc wszystkie containers mogą z niego korzystać. `kubectl get pod -o wide`

ReplicaSet - Stateless. Nie ma stanu, można uruchomić wiele kopii. Ensures a specified number of pod replica pods are running on Worker Node.

Scheduler - Stawia pody na workerach ale potem ich nie przenosi

Secret - Przechowuje passwords, tokens, keys. Per Namespace.

Service - Obiekt API Kubernetes, który zapewnia stabilny punkt dostępu do dynamicznie zmieniającego się zbioru Podów. Definiowany za pomocą selektora etykiet (selector). Jest abstrakcją sieciową, która udostępnia stały adres IP, nazwę DNS, port i load balancing dla grupy Podów, niezależnie od tego, jakie adresy IP mają te Pody i ile ich aktualnie działa.

StatefulSet - Ma stan, np. baza danych. Dane muszą być wysysłane do konkretnego pod'a. Volume podłączony na sztywno. Uruchamiane po kolei i zatrzymywane w odwrotnej kolejności.

Volume - Persistent storage for pods, local or remote \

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
