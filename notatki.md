# KCNA — Kubernetes and Cloud Native Associate

## 1. Cloud Native Fundamentals

- **Cloud Native Computing Foundation** — CNCF. Organization that hosts cloud native projects, including Kubernetes.
- **Kubernetes and Cloud Native Associate** — KCNA. Entry-level CNCF certification covering Kubernetes and cloud native architecture.

### Application Architecture

- **Monolithic** — A single large application containing all services; harder to scale and replace.
- **Microservices** — Small, independent, stateless services that can be deployed and scaled separately.

### Containers

- **Docker** — platform for building, distributing, and running containers; enables better server resource utilization.
- **Kubernetes** — platform for automated deployment, scaling, and management of containerized applications.

### Plugin Model

- **In-Tree** — Functionality built directly into the Kubernetes source code.
- **Out-of-Tree** — Functionality implemented by external plugins (e.g. CSI, CNI, cloud provider controllers).

### Kubernetes Distributions and Providers

- **Local / lightweight distributions:** `minikube`, `kind`, `k3s`, `k3d`, `microk8s`.
- **Managed Kubernetes:** GKE (Google), EKS (AWS), AKS (Azure), OKE (Oracle), IKS (IBM), DOKS (DigitalOcean), CIVO.
- **Multi-cluster management platforms:** Red Hat OpenShift, Rancher, VMware Tanzu, Platform9, Azure Arc, Google Anthos, Rafay, Weave Kubernetes Platform.
- **CNCF Certified Kubernetes Distribution** — a Kubernetes distribution that passed CNCF conformance tests and is compliant with upstream Kubernetes.

---

## 2. Kubernetes Architecture

### Control Plane

- **API Server (`kube-apiserver`)** — Central endpoint for `kubectl`, UIs, and HTTP/REST requests; the only component that talks directly to `etcd`.
- **etcd** — Distributed key-value store for the entire cluster state.
- **Scheduler** — Assigns new Pods to Nodes based on resources, affinity, taints/tolerations; does not move already running Pods.
- **Controller Manager** — The "brain" that drives actual cluster state toward desired state; includes Deployment, ReplicaSet, Node controllers, etc.
- **Cloud Controller Manager** — Integrates the cluster with the cloud provider (AWS, Azure, GCP); handles cloud-specific LoadBalancers, node routes, and node lifecycle. (Storage volumes are managed by CSI, not CCM.)
- **CoreDNS** — Cluster DNS server (`coredns`) running in the `kube-system` namespace; provides service discovery via DNS names for Services and Pods.

### Worker Nodes

- **Kubelet** — Agent on every Node; talks to the API Server and ensures Pod containers are running and healthy.
- **Container Runtime** — Runs containers (e.g. `containerd`, `CRI-O`).
- **Kube Proxy** — Recepcjonista. Manages network rules (e.g. `iptables`/`ipvs`) and routes traffic to Pods; implements `externalTrafficPolicy`/`internalTrafficPolicy`.

### Container Runtime Interface (CRI)

- **CRI** — standard API interface that lets **Kubelet** talk to any container runtime (`containerd`, `CRI-O`) in a uniform way.
- **CRI Path** — **API Server → Kubelet → CRI → Container Runtime → Containers**.

### Namespace

- Resource isolation scope in a cluster.
- Command: `kubectl get namespaces`.
- Kubernetes objects are either `cluster-scoped` (e.g. Node, Namespace, StorageClass) or `namespace-scoped` (e.g. Pod, Service, Deployment).

### Metadata

- **Labels** — identifying metadata used by selectors.
- **Annotations** — non-identifying, arbitrary metadata (e.g. for external tools).

---

## 3. Workloads

### Pod

- **Pod** — the smallest deployable unit in Kubernetes; contains one or more containers.
- Containers inside a Pod:
  - share `localhost` and can communicate via ports,
  - share Volumes,
  - share the network namespace (same IP).
- Pods are almost always managed indirectly through Controllers (Deployment, StatefulSet, etc.).
- Command: `kubectl get pod -o wide`.

### Probes

- **Probes** — diagnostic checks performed by the `Kubelet` on a container to determine its health and availability.
- **Liveness Probe** — checks if the container is still running; if it fails, the container is restarted.
- **Readiness Probe** — checks if the container is ready to accept traffic; if it fails, the Pod is removed from Service endpoints.
- **Startup Probe** — checks whether the application has started successfully; disables Liveness and Readiness checks until the application starts, useful for slow-starting containers.

### Deployment vs ReplicaSet vs StatefulSet

#### Deployment

- **Deployment: application type** `Stateless` — applications that can be scaled horizontally and replaced without keeping identity or persistent storage.
- **Deployment: manages** — `ReplicaSets`, which in turn create and manage the actual Pods.
- **Deployment: pod names** — `random hash` suffixes (e.g. `nginx-7d8f9b-xyz12`) that change every time a Pod is recreated.
- **Deployment: identity** — `none`; individual Pods are interchangeable and can be replaced at any time.
- **Deployment: storage** — `optional and shared`; when used, it is typically a `ReadWriteMany` volume shared by all replicas.
- **Deployment: create / delete** — `parallel`; all Pods are created and removed at the same time.
- **Deployment: typical Service** — `ClusterIP`, which provides internal load balancing and a stable DNS name.
- **Deployment: examples** — `nginx` web server, REST APIs, and other stateless frontends or backends.

#### ReplicaSet

- **ReplicaSet: application type** — `stateless` Pods that are identical and can run on any Node in the cluster.
- **ReplicaSet: manages** — `Pods` directly, ensuring the desired number of replicas is running.
- **ReplicaSet: pod names** — `random`, generated from a hash of the Pod template so they are not predictable.
- **ReplicaSet: identity** — `none`; Pods are not uniquely addressed and can be recreated freely.
- **ReplicaSet: storage** — `optional`; when used, it is usually shared storage rather than one volume per Pod.
- **ReplicaSet: create / delete** — `parallel`; all Pods are created and removed simultaneously.
- **ReplicaSet: typical Service** — `ClusterIP`, used to expose the replicas internally.
- **ReplicaSet: examples** — `middle layer` workers or backend services, though in practice usually managed by a Deployment.

#### StatefulSet

- **StatefulSet: application type** — `stateful` applications that require stable network identity and persistent storage.
- **StatefulSet: manages** — `Pods directly` and keeps a stable, ordered identity for each one.
- **StatefulSet: pod names** — `stable and ordered` (e.g. `db-0`, `db-1`, `db-2`) so each replica has a predictable name.
- **StatefulSet: identity** — `persistent`; each Pod keeps its name, network identity, and storage across restarts.
- **StatefulSet: storage** — `volumeClaimTemplates`; each Pod gets its own dedicated persistent volume.
- **StatefulSet: create / delete** — `ordered` (0, 1, 2...) when scaling up and `reverse order` when scaling down for safety.
- **StatefulSet: typical Service** — `Headless` (`clusterIP: None`), which exposes individual Pod DNS records instead of a virtual IP.
- **StatefulSet: examples** — `PostgreSQL`, `Kafka`, `ZooKeeper`, and other clustered databases.

- **Deployment** — declarative template for a stateless application; manages revisions and maintains the desired number of replicas through ReplicaSets.
- **Deployment Controller** — component inside `kube-controller-manager` that reconciles the declared Deployment state. May be complemented/replaced by GitOps tools (ArgoCD, FluxCD).
- Hierarchy: **Deployment → ReplicaSet → Pod** or **Deployment → (GitOps) → ReplicaSet → Pod**.

#### Deployment API object

- **Deployment: kind** — `Kubernetes API object` (`apps/v1 Deployment`) declared by the user to define the desired application state.
- **Deployment: location** — `etcd` via the API Server; it is the persistent source of truth for the desired state.
- **Deployment: created by** — `user`, `Helm`, or `GitOps` tools such as ArgoCD or FluxCD.
- **Deployment: role** — `declares desired state`, including the container image, number of replicas, and update strategy.

#### Deployment Controller

- **Deployment Controller: kind** — `Control process` running as part of `kube-controller-manager`.
- **Deployment Controller: location** — `kube-controller-manager` on the Control Plane.
- **Deployment Controller: created by** — `part of Kubernetes` itself; it is not created by users.
- **Deployment Controller: role** — `reconciles actual state` with the desired state by creating, updating, and scaling ReplicaSets.

### Jobs and CronJobs

- **Job** — runs a one-time task to completion.
- **CronJob** — runs Jobs periodically on a `cron` schedule.

### DaemonSet

- **DaemonSet** — ensures that exactly one copy of a Pod runs on every (or selected) Node.
- Examples: log collector, monitoring agent, CNI plugin.

---

## 4. Services and Networking

- **Service** — provides a stable virtual IP, DNS name, and load balancing for a set of Pods.
- **Load Balancing** — distributing incoming network traffic across multiple Pods or Nodes to ensure high availability, scalability, and reliability. In Kubernetes this is provided by kube-proxy (Service), cloud LoadBalancers, and Ingress/Gateway controllers.

### Service Types

- **ClusterIP** — `internal cluster` Service; the default type; provides a stable virtual IP and DNS name for a group of Pods, with internal load balancing.
- **NodePort** — `external` Service; exposes a static port (30000–32767) on every Node, routing traffic to the Service and its Pods.
- **LoadBalancer** — `external` Service; requests a cloud provider's load balancer and assigns an external IP to the Service.
- **ExternalName** — `DNS` Service; maps the Service name to an external DNS name (`CNAME`) without using a selector or proxying traffic.
- **Headless (`clusterIP: None`)** — `internal` Service that returns individual Pod IPs directly; used for direct Pod-to-Pod communication, most commonly with StatefulSet.

### Service Definition

- API object that provides a **stable access point** to a dynamic set of Pods.
- Works via a **label selector**; provides stable IP, DNS name, port, and load balancing.

### Endpoints and EndpointSlices

- **Endpoints** — object holding the list of Pod IPs and ports selected by a Service.
- **EndpointSlices** — newer scalable version of Endpoints; splits endpoints into smaller chunks (default up to 100 addresses per slice).

### Proxies

- **Proxy** — an intermediary that forwards network requests between a client and a target service, hiding the target's location and/or providing load balancing, security, or caching.
- **kube-proxy** — runs on every Node; maintains network rules (via `iptables`/`ipvs`/userspace) to forward traffic to Service endpoints.
- **kubectl proxy** — local command that creates a secure HTTP proxy from the user's machine to the Kubernetes API Server.
- **API Server proxy** — API Server endpoint that forwards requests directly to a Pod, Node, or Service (e.g. `/api/v1/namespaces/<ns>/pods/<pod>/proxy`).
- **Ingress / Reverse Proxy** — L7 (HTTP/HTTPS) proxy that routes external traffic to internal Services based on host/path rules.
- **Proxy / Load Balancer in front of API Servers** — external TCP/HTTP load balancer or reverse proxy (e.g. cloud LB, HAProxy, NGINX) that distributes `kubectl`/API traffic across multiple Control Plane nodes running `kube-apiserver` for high availability.
- **Cloud Load Balancer** — managed load balancing service provided by a cloud provider; typically provisioned automatically by a `LoadBalancer` Service or the Cloud Controller Manager.

### Networking
- **Egress** — traffic flowing from a Pod or Service to an external destination (outside the cluster). In case of AWS it uses Amazon VPC Container Network Interface (CNI) plugin to route traffic.
- **Ingress** — traffic flowing into the cluster from an external source (e.g. user, external service, or client) to a Service or Pod.


### Traffic Policies

#### External

- **externalTrafficPolicy: `Cluster`** — external traffic can reach Pods on any Node in the cluster; kube-proxy load balances across all Nodes, but the original client IP is usually hidden by `SNAT`.
- **externalTrafficPolicy: `Local`** — traffic reaches only Pods on the Node that received the request; preserves the original client IP, but may cause uneven distribution if not every Node runs a matching Pod.

#### Internal

- **internalTrafficPolicy: `Cluster`** — internal traffic can reach Pods on any Node in the cluster; this is the default and provides cluster-wide load balancing.
- **internalTrafficPolicy: `Local`** — internal traffic is routed only to Pods running on the same Node as the client Pod; reduces cross-Node traffic and latency.

### Ingress

- **Ingress** — resource defining HTTP/HTTPS routing rules from outside the cluster to internal Services.
- Requires an **Ingress Controller** (e.g. NGINX Ingress Controller, Traefik).

### CNI

- **CNI (Container Network Interface)** — standard specification and library for configuring network interfaces for containers; Kubernetes uses CNI plugins to assign Pods IP addresses, provide network connectivity, and enforce NetworkPolicy. Examples: **Calico**, **Cilium**, **Flannel**, **Weave Net**, **Canal** (Calico + Flannel), **AWS VPC CNI**, **Azure CNI**.

### Network Policy

- **NetworkPolicy** — Virtual Firewall for POD/namespaces communication.
- Works only when the CNI plugin supports it.

---

## 5. Storage

- **PersistentVolume (PV)** — Physical or remote storage resource in the cluster.
- **PersistentVolumeClaim (PVC)** — Storage request by a user/Pod; decouples storage configuration from the Pod.
- **StorageClass** — Defines storage tiers (e.g. `fast-ssd`, `standard`) and enables dynamic provisioning.

### StatefulSet and Storage

- **volumeClaimTemplates** — creates a separate PVC for each Pod.
- Volume is permanently bound to a specific replica (`db-0` → `pvc-db-0`).

---

## 6. Configuration and Security

### ConfigMap and Secret

- **ConfigMap** — Non-confidential configuration data (key-value). Can be mounted as env vars or files.
- **Secret** — Passwords, tokens, keys. Namespace-scoped; base64 encoded but not encrypted by default in `etcd`.

### Selectors

- **Label selector** — selects objects by labels.

  ```yaml
  # Pod
  metadata:
    labels:
      app: nginx
      env: prod
  ---
  # Service
  spec:
    selector:
      app: nginx
  ```

- **Field selector** — selects by built-in object fields, e.g. `status.phase=Running`.

  ```bash
  kubectl get pods --field-selector=status.phase=Running
  ```

- **Node selector** — assigns a Pod to Nodes with specific labels.

  ```yaml
  spec:
    nodeSelector:
      disktype: ssd
  ```

---

## 7. Manifests and kubectl

### Common Commands

```bash
kubectl apply -f resources.yaml              # apply a manifest
kubectl get pods -o wide                     # detailed Pod information
kubectl get namespaces                       # list Namespaces
kubectl get pods --field-selector=status.phase=Running
kubectl logs <pod>                           # container logs
kubectl describe <resource> <name>           # details and events
kubectl logs -n price-surf deployment/price-surf -f --tail=50
kubectl logs -n price-surf -l app=price-surf --tail=100

```

### YAML Manifest

- `---` in a single YAML file separates multiple resources.
- Each manifest usually contains: `apiVersion`, `kind`, `metadata`, `spec`.

Elementy Pod manifestu:
- metadata → nazwa, labels, annotations
- spec.containers → obraz, porty, zasoby, probes
- spec.volumes → dyski
- spec.affinity / tolerations → reguły schedulingu
- securityContext → uprawnienia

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
```

---

## 8. Additional KCNA Concepts

### GitOps and Application Delivery

- **GitOps** — declarative management of infrastructure/applications from a Git repository.
- **ArgoCD / FluxCD** — GitOps tools that sync cluster state with a repository.
- **Helm** — package manager for Kubernetes; uses manifest templates called charts.

### Observability

- **Metrics** — Prometheus, Kubernetes Metrics Server.
- **Logs** — collected from containers (`kubectl logs`, Fluentd, Fluent Bit).
- **Traces** — Jaeger, OpenTelemetry.

### Service Mesh

- **Service Mesh** — communication layer between microservices providing TLS, retries, circuit breakers. Examples: Envoy, Istio, Linkerd.
- **Sidecar Pattern** — each application Pod gets an additional proxy container (sidecar, e.g. Envoy) that intercepts all inbound and outbound network traffic, enabling mesh features without changing the application code.
- **Envoy** — może przekazywać ruch HTTP/gRPC/TCP, wykonywać load balancing, obsługiwać TLS.



Kubernetes API Objects
│
├── Workloads
│   ├── Pod
│   ├── Deployment
│   ├── ReplicaSet
│   ├── StatefulSet
│   ├── DaemonSet
│   ├── Job
│   └── CronJob
│
├── Networking
│   ├── Service
│   ├── Ingress
│   └── NetworkPolicy
│
├── Configuration
│   ├── ConfigMap
│   └── Secret
│
├── Storage
│   ├── PersistentVolume
│   ├── PersistentVolumeClaim
│   └── StorageClass
│
└── Cluster
    ├── Namespace
    ├── Node
    └── ResourceQuota


- **4C's** — Cloud, Cluster, Container, Code

- **AAA** — Authentication, Authorization, Accounting

# CBCF Governance Structure
- **Governing Board** — marketing, business oversight. Contains: Marketing Committee
- **Technical Oversight Committee** — defining and maintaining technical vision. Contains: Special Interest Groups (SIGs)
- **End User Community** — providing feedback from companies and startups. Contains End User SIGs, User Groups.

- **CNCF Charter** — structure, mission, membership tiers, definition of projects, gov policies, code of conduct, definitions, rules

- **CNCF Values** — fast is better than slow, open, fair, strong technical identity, clear boundaries, scalable, platform agnostic

- **CNCF Project Maturity Levels** — Sandbox, Incubating, Graduated

- **Serverless** — dynamic allocation of resources based on workload.

- **Open Policy Agent (OPA)** — general-purpose policy engine that enables policy-as-code. In Kubernetes it is commonly used (often via Gatekeeper) as a validating/mutating admission controller to enforce custom policies (e.g., required labels, image registries, resource limits).

- **Why might you use multiple custom schedulers alongside default scheduler?** — To support specialized scheduling needs that the default scheduler cannot handle well (e.g., gang scheduling for AI/ML jobs)

- **config file for kubectl** — kubeconfig

- **Kubernetes SIG** — Special Interest Group – a community group focused on a specific area of Kubernetes (e.g., SIG Node, SIG Network, SIG Storage, SIG Apps).

- **Prometheus metrics collecting model** — pull

- **Static Pods vs. Pods created by DaemonSet** — Static Pods: Managed directly by the kubelet on a specific node (manifests in a local directory). Independent of the API server; mainly used for control-plane bootstrapping. DaemonSet Pods: Managed by the DaemonSet controller via the API server. Automatically ensure one Pod runs on every (or selected) node; support rolling updates, scaling, and full Kubernetes lifecycle management.

- **Scheduler Profiles** — A way to configure different sets of scheduling plugins and behaviors inside a single kube-scheduler instance. Each profile has a unique name; Pods select a profile via spec.schedulerName. Allows multiple scheduling strategies without running separate scheduler processes.

- **Group overseeing overall direction of the Kubernetes project** — Kubernetes Steering Committee. The governing body that provides high-level oversight of project governance, bylaws, values, structure, and non-technical direction.

- **gVisor** — Open-source userspace application kernel that reimplements the Linux syscall interface (the "Sentry") and uses the OCI runtime `runsc` to sandbox containers in Docker or Kubernetes (e.g., GKE Sandbox), reducing host-kernel attack surface.

- **Popular service mesh solutions** — Istio, Linkerd, Consul Connect, Cilium (eBPF-based, sidecar-less), and Kuma. They provide mTLS, traffic management, observability, and resilience for service-to-service communication.

- **Czy da się przełączyć trwale na dany namespace?** — Yes — set the default namespace for the current context with `kubectl config set-context --current --namespace=<namespace>`. This is stored in kubeconfig and persists across commands; `kubens <namespace>` or editing `~/.kube/config` does the same.

- **Affinity vs. Anti-Affinity** — Affinity: Binds Pods to Nodes/other Pods based on labels (nodeAffinity, podAffinity, podAntiAffinity). Anti-Affinity: Prevents Pods from being scheduled together (preferredDuringScheduling, requiredDuringScheduling). Used for spreading or co-locating workloads.

W to wątpię. W pytaniu name nie mogło być użyte.
- **Which labels can be used to match to pod?** — Any key-value labels in the Pod's `metadata.labels`; Services and controllers match Pods with `selector.matchLabels` (equality) and/or `selector.matchExpressions` (set-based). Annotations cannot be used as selectors.

- **Imperative Deployment** — Specifying the exact steps required to achieve a desired state, rather than just defining the end state.


https://www.facebook.com/reel/2222437985219825

- **Declarative Deployment** — Opisujesz pożądany stan → Kubernetes sam go utrzymuje.

- **StorageClass** — Szablon dynamicznego tworzenia PersistentVolume (typ dysku, provisioner, parametry).

- **volumeBindingMode** — Kiedy volume jest wiązany z PVC: Immediate lub WaitForFirstConsumer.

- **WaitForFirstConsumer** — Volume powstaje dopiero gdy Pod zostanie zaplanowany na node (uwzględnia topologię).

- **API Server** — Główny punkt wejścia do Kubernetes API. Wszystko idzie przez niego.

- **PodPriority** — Priorytet Poda przy schedulingu i eviction (im wyższy, tym ważniejszy).

- **PriorityClass** — Nazwany priorytet (mapuje nazwę → wartość liczbowa).

- **EncryptionConfig** — Konfiguracja szyfrowania danych w etcd (Secrets itp.).

- **emptyDir** — Tymczasowy volume żyjący tylko tak długo jak Pod. Znika wraz z Podem.

- **Taints + Tolerations (unikalne klucze)** — Taint odstrasza Pody. Toleration pozwala Podowi na dany taint. Unikalne klucze = precyzyjna izolacja node’ów.

- **RBAC** — Kontrola dostępu: Role + RoleBinding (kto co może robić).

- **Budowa manifestu** — apiVersion + kind + metadata + spec

- **Saga Pattern** — Rozproszona transakcja z kompensującymi akcjami (rollback krok po kroku).

- **Circuit Breaker** — Wyłącznik: po serii błędów przestaje wołać usługę (fail-fast).

- **Event Sourcing** — Stan = sekwencja zdarzeń. Aktualny stan = replay eventów.

- **HPA vs VPA** — HPA → więcej/mniej Podów (skalowanie poziome). VPA → więcej/mniej CPU/RAM w istniejącym Podzie (skalowanie pionowe)

- **podAffinity** — „Chcę być blisko tych Podów” (ten sam node / strefa).

- **Contour** — Ingress Controller oparty o Envoy.

- **MetalLB** — Load Balancer dla bare-metal Kubernetes (nadaje zewnętrzne IP).

- **Calico** — CNI + Network Policy (sieć i reguły ruchu między Podami).

- **headless Service** — Service bez ClusterIP. Zwraca bezpośrednio IP Podów (używane ze StatefulSetami i DNS).

- **Istio elements and functions** — Istio to service mesh: Pilot (zarządzanie ruchem), Citadel (security), Galley (konfiguracja), Sidecar (Envoy proxies), Mixer (monitoring, logging, quotas), Pilot (traffic management), Citadel (security), Galley (configuration), Sidecar (Envoy proxies), Mixer (monitoring, logging, quotas).