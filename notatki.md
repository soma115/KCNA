# KCNA — Kubernetes and Cloud Native Associate

## 1. Cloud Native Fundamentals

- **Cloud Native Computing Foundation** — CNCF. Organization that hosts cloud native projects, including Kubernetes.
- **Kubernetes and Cloud Native Associate** — KCNA. Entry-level CNCF certification covering Kubernetes and cloud native architecture.

### Application Architecture

- **Monolithic** -  A single large application containing all services; harder to scale and replace.
- **Microservices** - Small, independent, stateless services that can be deployed and scaled separately.

### Containers

- **Docker** — platform for building, distributing, and running containers; enables better server resource utilization.
- **Kubernetes** — platform for automated deployment, scaling, and management of containerized applications.

### Plugin Model

- **In-Tree** - Functionality built directly into the Kubernetes source code.
- **Out-of-Tree** - Functionality implemented by external plugins (e.g. CSI, CNI, cloud provider controllers).

### Kubernetes Distributions and Providers

- **Local / lightweight distributions:** `minikube`, `kind`, `k3s`, `k3d`, `microk8s`.
- **Managed Kubernetes:** GKE (Google), EKS (AWS), AKS (Azure), OKE (Oracle), IKS (IBM), DOKS (DigitalOcean), CIVO.
- **Multi-cluster management platforms:** Red Hat OpenShift, Rancher, VMware Tanzu, Platform9, Azure Arc, Google Anthos, Rafay, Weave Kubernetes Platform.
- **CNCF Certified Kubernetes Distribution** — a Kubernetes distribution that passed CNCF conformance tests and is compliant with upstream Kubernetes.

---

## 2. Kubernetes Architecture

### Control Plane

- **API Server (`kube-apiserver`)** - Central endpoint for `kubectl`, UIs, and HTTP/REST requests; the only component that talks directly to `etcd`.
- **etcd** - Distributed key-value store for the entire cluster state.
- **Scheduler** - Assigns new Pods to Nodes based on resources, affinity, taints/tolerations; does not move already running Pods.
- **Controller Manager** - The "brain" that drives actual cluster state toward desired state; includes Deployment, ReplicaSet, Node controllers, etc.
- **Cloud Controller Manager** - Integrates the cluster with the cloud provider (AWS, Azure, GCP); handles LoadBalancers, volumes, and routes.

### Worker Nodes

- **Kubelet** - Agent on every Node; talks to the API Server and ensures Pod containers are running and healthy.
- **Container Runtime** - Runs containers (e.g. `containerd`, `CRI-O`).
- **Kube Proxy** - Manages network rules (e.g. `iptables`/`ipvs`) and routes traffic to Pods; implements `externalTrafficPolicy`/`internalTrafficPolicy`.

### Container Runtime Interface (CRI)

- **CRI** - standard API interface that lets **Kubelet** talk to any container runtime (`containerd`, `CRI-O`) in a uniform way.
- CRI Path - **API Server → Kubelet → CRI → Container Runtime → Containers**.
- CRI assures that - assures that Kubernetes remains independent of the specific runtime.

### Namespace

- Resource isolation scope in a cluster.
- Command: `kubectl get namespaces`.
- Object scopes: `cluster-wide`, `multi-namespace`, `single-namespace`.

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

### Deployment vs ReplicaSet vs StatefulSet

| Aspect                  | Deployment            | ReplicaSet         | StatefulSet                                |
|-------------------------|-----------------------|--------------------|--------------------------------------------|
| **Application type**    | stateless             | stateless          | stateful                                   |
| **Manages**             | ReplicaSets           | Pods               | Pods directly                              |
| **Pod names**           | random (hash)         | random             | stable, ordered (`db-0`, `db-1`)           |
| **Identity**            | none                  | none               | persistent                                 |
| **Storage**             | optional, shared      | optional           | `volumeClaimTemplates` — one volume per Pod |
| **Create / delete**     | parallel              | parallel           | ordered / reverse order                    |
| **Typical Service**     | `ClusterIP`           | `ClusterIP`        | `Headless`                                 |
| **Examples**            | nginx, API            | middle layer       | PostgreSQL, Kafka, ZooKeeper               |

- **Deployment** — declarative template for a stateless application; manages revisions and maintains the desired number of replicas through ReplicaSets.
- **Deployment Controller** — component inside `kube-controller-manager` that reconciles the declared Deployment state. May be complemented/replaced by GitOps tools (ArgoCD, FluxCD).
- Hierarchy: **Deployment → ReplicaSet → Pod** or **Deployment → (GitOps) → ReplicaSet → Pod**.

| What is it?    | Deployment                 | Deployment Controller     |
|----------------|----------------------------|---------------------------|
| Kind           | Kubernetes API object      | Control process           |
| Location       | `etcd` (via API Server)    | `kube-controller-manager` |
| Created by     | user / Helm / GitOps       | part of Kubernetes        |
| Role           | declares desired state     | reconciles actual state   |

### Jobs and CronJobs

- **Job** — runs a one-time task to completion.
- **CronJob** — runs Jobs periodically on a `cron` schedule.

### DaemonSet

- **DaemonSet** — ensures that exactly one copy of a Pod runs on every (or selected) Node.
- Examples: log collector, monitoring agent, CNI plugin.

---

## 4. Services and Networking

### Service Types

| Type                              | Scope           | Usage                                                                 |
|-----------------------------------|-----------------|-----------------------------------------------------------------------|
| **ClusterIP**                     | internal cluster | Default; stable virtual IP and DNS for a group of Pods.              |
| **NodePort**                      | external        | Exposes the service on a static port (30000-32767) of each Node.     |
| **LoadBalancer**                  | external        | Exposes the service via the cloud provider's load balancer.          |
| **ExternalName**                  | DNS             | Maps a Service to a DNS name without using a selector.               |
| **Headless** (`clusterIP: None`)  | internal        | Returns individual Pod IPs; commonly used with StatefulSet.          |

### Service Definition

- API object that provides a **stable access point** to a dynamic set of Pods.
- Works via a **label selector**; provides stable IP, DNS name, port, and load balancing.

### Endpoints and EndpointSlices

- **Endpoints** — object holding the list of Pod IPs and ports selected by a Service.
- **EndpointSlices** — newer scalable version of Endpoints; splits endpoints into smaller chunks (default up to 100 addresses per slice).

### Traffic Policies

| Traffic type            | `Cluster`                                                  | `Local`                                                                          |
|-------------------------|------------------------------------------------------------|----------------------------------------------------------------------------------|
| **externalTrafficPolicy** | External traffic can reach Pods on any Node.              | Traffic reaches only Pods on the Node that received the request; preserves client IP. |
| **internalTrafficPolicy** | Internal traffic can reach Pods on any Node.              | Internal traffic reaches only local Pods; reduces cross-Node traffic.            |

### Ingress

- **Ingress** — resource defining HTTP/HTTPS routing rules from outside the cluster to internal Services.
- Requires an **Ingress Controller** (e.g. NGINX Ingress Controller, Traefik).

### Network Policy

- **NetworkPolicy** — Pod/namespace-level firewall that decides which traffic between Pods/namespaces is allowed.
- Works only when the CNI plugin supports it.

---

## 5. Storage

- **PersistentVolume (PV)** - Physical or remote storage resource in the cluster.
- **PersistentVolumeClaim (PVC)** - Storage request by a user/Pod; decouples storage configuration from the Pod.
- **StorageClass** - Defines storage tiers (e.g. `fast-ssd`, `standard`) and enables dynamic provisioning.

### StatefulSet and Storage

- `volumeClaimTemplates` - creates a separate PVC for each Pod.
- Volume is permanently bound to a specific replica (`db-0` → `pvc-db-0`).

---

## 6. Configuration and Security

### ConfigMap and Secret

- **ConfigMap** - Non-confidential configuration data (key-value). Can be mounted as env vars or files.
- **Secret** - Passwords, tokens, keys. Namespace-scoped; base64 encoded but not encrypted by default in `etcd`.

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
```

### YAML Manifest

- `---` in a single YAML file separates multiple resources.
- Each manifest usually contains: `apiVersion`, `kind`, `metadata`, `spec`.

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

- **Service Mesh** — communication layer between microservices providing TLS, retries, circuit breakers.
- Examples: Istio, Linkerd.
