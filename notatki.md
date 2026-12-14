# KCNA — Kubernetes and Cloud Native Associate

<a class="contents-float" href="#contents" aria-label="Jump to contents">Contents ↑</a>

These notes follow the current KCNA exam blueprint: Kubernetes Fundamentals (44%), Container Orchestration (28%), Cloud Native Application Delivery (16%), and Cloud Native Architecture (12%). The exam is online, proctored, multiple choice, and 90 minutes long.

The official curriculum lists domains and competencies rather than a closed list of questions. Use these notes to learn the core concepts, differences, and relationships; focus on choosing the component or resource that fits a scenario.

## Contents

1. [Kubernetes Fundamentals — 44%](#1-kubernetes-fundamentals--44)
    - [Core concepts and architecture](#core-concepts-and-architecture)
    - [Objects and workloads](#objects-and-workloads)
    - [Containerization and images](#containerization-and-images)
    - [Administration and scheduling](#administration-and-scheduling)
    - [Minimal Deployment and Service](#minimal-deployment-and-service)
2. [Container Orchestration — 28%](#2-container-orchestration--28)
    - [Networking](#networking)
    - [Security](#security)
    - [Troubleshooting](#troubleshooting)
    - [Storage](#storage)
3. [Cloud Native Application Delivery — 16%](#3-cloud-native-application-delivery--16)
    - [Debugging delivery and applications](#debugging-delivery-and-applications)
4. [Cloud Native Architecture — 12%](#4-cloud-native-architecture--12)
    - [Principles, ecosystem, and community](#principles-ecosystem-and-community)
    - [Observability](#observability)
5. [kubectl Quick Reference](#5-kubectl-quick-reference)
6. [KCNA Exam Signals](#6-kcna-exam-signals)

Current scope: [Linux Foundation KCNA](https://training.linuxfoundation.org/certification/kubernetes-cloud-native-associate/), [KCNA program changes](https://training.linuxfoundation.org/kcna-program-changes/), and the [CNCF Curriculum](https://github.com/cncf/curriculum/blob/main/KCNA_Curriculum.pdf).

| Domain | Weight | Official competencies |
|---|---:|---|
| Kubernetes Fundamentals | 44% | Kubernetes Core Concepts, Administration, Scheduling, Containerization |
| Container Orchestration | 28% | Networking, Security, Troubleshooting, Storage |
| Cloud Native Application Delivery | 16% | Application Delivery, Debugging |
| Cloud Native Architecture | 12% | Observability, Cloud Native Ecosystem and Principles, Cloud Native Community and Collaboration |

## 1. Kubernetes Fundamentals — 44%

### Core concepts and architecture

- **Kubernetes** orchestrates containerized applications. You declare the desired state; controllers continuously try to make the actual state match it.
- **Docker and Kubernetes are not alternatives at the same layer.** Docker tooling can build and run containers; Kubernetes orchestrates containerized workloads across a cluster.
- A **cluster** contains a control plane and worker nodes. A **Pod** is the smallest deployable and schedulable Kubernetes unit; it usually contains one application container, but may contain closely coupled containers. Pods are scheduled as a unit.
- **Control plane:** `kube-apiserver` exposes the Kubernetes API; `etcd` stores cluster API data; `kube-scheduler` selects a node for an unassigned Pod; `kube-controller-manager` runs reconciliation controllers such as Deployment, ReplicaSet, Node, Job, Namespace, and ServiceAccount controllers.
- Controllers watch resources through the API server and act when declared and observed state differ. For example, a Deployment controller creates/updates a ReplicaSet, which maintains the requested number of Pods. The API server does not start containers itself.
- **Worker node:** `kubelet` watches Pods assigned to the node and ensures their containers run; the container runtime (e.g. `containerd` or `CRI-O`) runs them through the Container Runtime Interface (**CRI**). `kube-proxy`, or an equivalent implementation, typically handles Service traffic forwarding.
- **`cloud-controller-manager`** contains cloud-provider-specific control loops, such as node lifecycle, routes, or load balancers. It may be absent in local or bare-metal clusters.
- **CoreDNS** is a common cluster add-on for DNS-based Service discovery, not a core control-plane component.
- Components communicate through the Kubernetes API. The scheduler places unassigned Pods; it does not move already-running Pods. The kubelet runs assigned Pods; it does not choose their nodes.
- Accepted state changes are persisted through the API server to etcd; users and ordinary components do not write directly to etcd.
- **Static Pods** are managed directly by a kubelet from local manifest files, not through the usual API-driven controllers; they are different from DaemonSet Pods, which are managed by the DaemonSet controller.

### Objects and workloads

- A typical object has `apiVersion`, `kind`, `metadata`, and `spec`; `status` reports observed state. YAML documents can contain multiple objects separated by `---`.
- **Namespace** groups namespaced resources but is not, by itself, a security boundary. `Node`, `Namespace`, and `PersistentVolume` are cluster-scoped; `Pod`, `Service`, and `Deployment` are namespaced.
- **Labels** identify/select objects; **selectors** match labels. **Annotations** hold descriptive metadata and are not used for selection.
- **Deployment** manages ReplicaSets and rolls out interchangeable replicas. **ReplicaSet** maintains a target Pod count. **StatefulSet** provides stable identity and can create a PVC per replica.
- **DaemonSet** maintains one Pod on each node that matches its node selectors/affinity and tolerations; it automatically adds a Pod when a new eligible node joins. It is commonly used for per-node agents such as log collectors, monitoring agents, or network components—not for a fixed replica count.
- A **Job controller** creates and monitors Pods until the requested work completes successfully. By default, a Job needs one successful completion and runs one Pod at a time. `completions` sets the required number of successful Pods; `parallelism` sets the maximum number running at once.
- When a Job Pod fails, `restartPolicy: OnFailure` restarts its container in that Pod, while `Never` lets the Job create a replacement Pod. `backoffLimit` (default `6`) limits retries; once the limit is exceeded, the Job becomes `Failed`. After all requested completions succeed, it becomes `Complete`. A Job is finite work, unlike a Deployment, which keeps a desired number of application replicas running.
- A **CronJob** uses a cron-formatted schedule to create Jobs; it creates Jobs, not Pods directly (`CronJob → Job → Pod(s)`). Its `concurrencyPolicy` applies to Jobs from that CronJob: `Allow` permits overlap (default), `Forbid` skips a run if the previous Job is still active, and `Replace` replaces the active Job. `suspend: true` pauses future Job creation. Since schedule reconciliation can occasionally produce missed or duplicate runs, make scheduled tasks safe to retry (idempotent).
- **ConfigMap** stores non-sensitive configuration; **Secret** stores sensitive values. Environment variables sourced from either are not refreshed inside a running process; restart the process/Pod to pick up changed values.
- Typical ownership: `Deployment → ReplicaSet → Pod`. Usually manage the Deployment rather than creating its ReplicaSet directly.
- An **init container** runs to completion before application containers. A **sidecar** is an additional container that supports the main application. Containers in a Pod can share volumes.
- StatefulSet, DaemonSet, Job, and CronJob are **not** Deployments: they are distinct workload controllers with different rollout, identity, scheduling, or completion semantics.

### Containerization and images

- An **image** is an immutable template; a **container** is a running instance of an image. Images are stored in registries such as Docker Hub or Harbor. A tag can be moved; a digest identifies image content.
- Images use reusable layers, which can reduce storage and transfer.
- `imagePullPolicy` controls when Kubernetes asks the runtime to pull an image. `imagePullSecrets` can provide credentials for private registries. A wrong tag, missing image, or denied access can cause `ErrImagePull` / `ImagePullBackOff`.
- **OCI** defines open container image and runtime standards. **CRI** is the Kubernetes-to-runtime interface; Docker Engine is not required on Kubernetes nodes (the in-tree dockershim was removed).
- Containers share the host kernel while using operating-system isolation; a virtual machine runs a separate guest operating system. A container is not a full VM.
- `runc` is the standard low-level OCI runtime used underneath containerd/CRI-O; it runs containers directly on the host kernel. **Sandboxed runtimes** add stronger isolation for untrusted or sensitive workloads at some performance/compatibility cost:
  - **runsc** (gVisor) intercepts system calls in a userspace application kernel instead of letting the container talk to the host kernel directly.
  - **Kata Containers** runs each container inside a lightweight virtual machine, giving a hardware-virtualization boundary closer to a VM.
- Kubernetes selects such runtimes through a **RuntimeClass** referenced by `runtimeClassName` in the Pod spec; the container runtime must support it.

### Administration and scheduling

- `kubectl` reads configuration from a **kubeconfig** file; the current **context** selects a cluster, user, and optionally a default namespace. `kubectl config set-context` edits a context entry. Check the context before making changes.
- **Declarative** workflow: describe the desired objects in manifests and use `kubectl apply`. **Imperative** workflow: issue a direct command such as `kubectl create`. Manifests are repeatable and can be version-controlled.
- See [Objects and workloads](#objects-and-workloads) for standard manifest fields. Use `kubectl explain` for field documentation; `kubectl diff -f` previews changes.
- **Requests** are used primarily by the scheduler when choosing a node. **Limits** cap actual runtime use: CPU use above a limit is throttled, and exceeding a memory limit can result in `OOMKilled`.
- CPU is measured in cores: `requests.cpu: "5"` means 5 CPUs (physical or virtual cores); `"500m"` means half a CPU.
- The scheduler filters out nodes that cannot satisfy Pod requirements, then scores feasible nodes. No feasible node leaves the Pod unscheduled, usually `Pending`.
- `nodeSelector` and node affinity select nodes by labels; Pod affinity/anti-affinity positions Pods relative to other Pods. A **taint** repels Pods; a matching **toleration** permits scheduling but does not attract a Pod by itself.
- **Liveness probe** failure can restart a container. **Readiness probe** controls whether it receives Service traffic; it does not restart the container. **Startup probe** delays liveness/readiness checks while a slow-starting container initializes.
- **ResourceQuota** limits aggregate use in a Namespace; **LimitRange** can set defaults or allowed per-resource ranges.
- For node maintenance, `cordon` prevents new scheduling, `drain` evicts eligible workloads, and `uncordon` allows scheduling again.

### Minimal Deployment and Service

The Service selector and Deployment selector must match the labels on the Pod template.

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

- `containerPort` documents a port in the container; it does not publish the port outside the Pod. A Service provides stable access.

<p class="back-to-contents"><a href="#contents">Back to contents ↑</a></p>

## 2. Container Orchestration — 28%

### Networking

- Each Pod has a cluster IP and a network namespace shared by its containers, so they can communicate over `localhost`. The **CNI** (Container Network Interface) plugin provides Pod-to-Pod connectivity, including across nodes.
- A **Service** provides stable discovery/access to a changing set of Pods selected by labels. Matching backends are represented by **EndpointSlices**; unready Pods are normally excluded from Service traffic.
- Service `port` is where clients connect; `targetPort` is the backend application port.
- **Service types:**
  - `ClusterIP` (default) gives the Service a stable virtual IP and DNS name reachable inside the cluster.
  - `NodePort` exposes the same port on each node IP (by default from `30000`–`32767`) and forwards traffic to the Service; external reachability still depends on routing/firewall rules.
  - `LoadBalancer` asks an integrated provider/controller to provision an external load balancer. Availability and implementation depend on the environment.
  - `ExternalName` creates a DNS CNAME to an external name; it does not proxy traffic and has no selector or EndpointSlices.
- A **headless Service** is not a separate `type`: set `clusterIP: None` to omit the virtual IP. DNS returns endpoint addresses directly, often for StatefulSet discovery.
- CoreDNS provides cluster DNS. A Service name is commonly `<service>.<namespace>.svc.cluster.local`; a client in the same namespace can often use just `<service>`.
- **`kube-proxy`** maintains per-node forwarding rules so traffic sent to a Service virtual IP (ClusterIP) or node port reaches a ready backend Pod. It watches the API server for Service and EndpointSlice changes and programs rules in iptables or IPVS — despite its name, modern kube-proxy forwards through kernel rules rather than proxying each connection in user space.
- kube-proxy typically runs as a DaemonSet on every node. It does not provide Pod-to-Pod connectivity (that is the CNI plugin's job) nor DNS (CoreDNS); its role is Service traffic forwarding. Some network implementations (e.g. eBPF-based) can replace kube-proxy entirely.
- **Ingress** describes HTTP/HTTPS routing rules to Services and requires an Ingress Controller to implement them. **Gateway API** is a newer, more expressive, role-oriented successor and also requires a controller/implementation.
- Unlike those routing layers, **CoreDNS** only resolves names to addresses — it does not route application traffic.
- **NetworkPolicy** defines allowed ingress and/or egress traffic for selected Pods. Enforcement depends on the CNI plugin.
- Keep the plugin interfaces distinct: **CNI** = networking, **CRI** = container runtime, **CSI** = storage.

### Security

- **Authentication** identifies a client; **authorization** checks whether it may perform an action; **admission** can validate or mutate a request before it is stored.
- **RBAC:** `Role` / `ClusterRole` define permissions; `RoleBinding` / `ClusterRoleBinding` grant them to users, groups, or ServiceAccounts. `Role` and `RoleBinding` are namespace-scoped; cluster roles/bindings can grant cluster-wide permissions. A role alone grants nothing without a binding.
- Use least privilege. A **ServiceAccount** is an identity used by a Pod to access the API.
- Built-in subjects: `system:authenticated` matches every authenticated user, `system:unauthenticated` matches anonymous users, and `system:masters` is a highly privileged group that bypasses ordinary RBAC checks. `system:serviceaccount:<namespace>:<name>` identifies a particular ServiceAccount.
- **SecurityContext** controls settings such as UID, Linux capabilities, privilege escalation, and a read-only root filesystem. Prefer non-root and avoid privileged containers unless needed.
- A **Secret** is not encrypted just because its value is Base64-encoded. Restrict access with RBAC; encryption at rest in etcd depends on the cluster's `EncryptionConfiguration` and is not enabled by default.
- **Pod Security Admission** enforces the Pod Security Standards profiles `Privileged`, `Baseline`, and `Restricted` (from least to most restrictive).
- **Admission policy engines** such as OPA/Gatekeeper or Kyverno can enforce custom policies at admission time, for example requiring specific fields in manifests.
- Supply-chain hygiene includes using trusted images and scanning/verifying them. Do not bake secrets into images or commit them as plaintext manifests.
- **ResourceQuota** and **LimitRange** manage resource consumption; they do not grant or restrict API permissions.

### Troubleshooting

Troubleshooting means finding the first failed handoff, then checking evidence for that layer. Do not assume that one status proves the whole application is healthy.

1. **Confirm scope:** check the kubeconfig context and namespace; verify you are inspecting the intended object.
2. **Inspect evidence:** use `kubectl get` for state, `kubectl describe` for conditions and Events, and logs for process output. Events often identify scheduling, image-pull, mount, or probe failures.
3. **Trace the workload path:** API request accepted → controller creates workload objects → scheduler assigns a node → kubelet/runtime starts containers → probes report health → Service selects ready endpoints → DNS/network lets the client reach the application.
4. **Change one layer at a time:** compare selectors, ports, image, configuration, resource requests, storage, and policies with the observed status. Verify the result after each change.

| Symptom | What to check first |
|---|---|
| Pod `Pending` / `FailedScheduling` | Events; node capacity vs. requests; node selectors/affinity; taints/tolerations; quotas; PVC binding. `Pending` does not necessarily mean CPU or memory alone. |
| `ErrImagePull` / `ImagePullBackOff` | Image name/tag/digest; registry reachability; private-registry credentials in `imagePullSecrets`; Events. |
| `ContainerCreating` takes a long time | Events for image pulls, volume mounts, CNI/network setup, or runtime errors. |
| `CrashLoopBackOff` | Current and previous logs; exit code; command/arguments; ConfigMap/Secret and mounts; dependencies; probe settings. The backoff is a symptom, not the root cause. |
| `OOMKilled` or slow CPU-bound app | Memory usage and memory limit; CPU throttling and CPU limit; requests, node pressure, and Events. |
| Pod is `Running` but not `Ready` | Readiness probe, application startup/health, and required configuration/dependencies. `Running` is a Pod phase, not proof of readiness. |
| Service has no endpoints or traffic fails | Service selector vs. Pod labels; EndpointSlices; Pod readiness; Service `port`/`targetPort`; whether the app listens on the Pod interface and expected port. |
| Service name does not resolve | Service name and namespace; DNS search/FQDN; CoreDNS Pods and Events; distinguish DNS discovery from network reachability. |
| Node is `NotReady` | Node conditions and Events; kubelet/runtime health; disk, memory, or PID pressure; node networking. |
| Deployment rollout stalls | `kubectl rollout status`; Deployment/ReplicaSet events; desired vs. available replicas; image, selector, quota, and readiness probe. |
| PVC remains `Pending` | Requested capacity/access mode; StorageClass; PV match/binding; CSI provisioner and Events. |
| Job fails or keeps retrying | Job status and Events; Pod logs/exit code; command and input; retry/backoff settings and CronJob schedule/concurrency. |

Pod **phases** are `Pending`, `Running`, `Succeeded`, `Failed`, and `Unknown`. `Ready` is a condition, not a phase. Container states are `Waiting`, `Running`, and `Terminated`. `CrashLoopBackOff` and `ImagePullBackOff` are waiting reasons, not Pod phases.

Use the [kubectl Quick Reference](#5-kubectl-quick-reference) for common `get`, `describe`, Events, logs, and `exec` commands. `kubectl logs --previous` shows the previous terminated container instance. `kubectl exec` requires a running container and the requested executable to exist in its image. `kubectl top` requires a metrics source, commonly Metrics Server. `kubectl auth can-i` checks the caller's authorization; it does not test network access or application health. `kubectl debug` can add an **ephemeral container** to a running Pod (or create a debug copy of it) — useful when the application image has no shell or troubleshooting tools.

<p class="back-to-contents"><a href="#contents">Back to contents ↑</a></p>

### Storage

- A **Volume** is mounted into containers. `emptyDir` is temporary and is removed with the Pod; containers in that Pod can share it. ConfigMaps and Secrets can also be mounted as files.
- **PersistentVolume (PV)** is a storage resource; **PersistentVolumeClaim (PVC)** is a request used by a Pod; **StorageClass** describes dynamic provisioning.
- A PVC binds to a suitable PV or triggers provisioning through its StorageClass. Pods reference PVCs rather than provider-specific storage directly.
- `volumeBindingMode: WaitForFirstConsumer` delays PV provisioning/binding until a Pod using the PVC is scheduled. A common cause of a PVC stuck in `Pending` is a missing StorageClass or provisioner.
- Common access modes include `ReadWriteOnce`, `ReadOnlyMany`, and `ReadWriteMany`; support depends on the storage driver. They are not application-level write locks.
- A PV reclaim policy controls what happens to storage after its claim is released. Deleting a Pod normally does not delete its PVC.
- **CSI** is the Container Storage Interface. A StatefulSet can create a separate PVC for each replica with `volumeClaimTemplates`.

<p class="back-to-contents"><a href="#contents">Back to contents ↑</a></p>

## 3. Cloud Native Application Delivery — 16%

- **CI (Continuous Integration)** automates integration, testing, and often building an artifact/image. **CD (Continuous Delivery/Deployment)** automates preparing or deploying changes.
- Typical flow: source code → tests/build → versioned image → container registry → deployment. Build an image once and promote that artifact; keep environment configuration separate, e.g. in ConfigMaps/Secrets.
- **GitOps** stores desired state in Git. A controller such as Argo CD or Flux compares the repository with cluster state and reconciles differences. CI commonly builds/tests; the GitOps controller deploys the declared state.
- **Helm** packages Kubernetes resources in charts (templates, values, and metadata); an installed chart instance is a release.
- **Kustomize** customizes base manifests using overlays without a templating language; it can be used with `kubectl apply -k`.
- **RollingUpdate** gradually replaces Pods; **Recreate** kills the old Pods **before** creating new ones, so it causes downtime even if the new version is faulty. **Blue/green** switches between two environments; **canary** sends a portion of traffic to a new version before full rollout.
- Deployments keep rollout revisions. `kubectl rollout status` follows progress; `history` shows revisions; `undo` performs a **rollback** to an earlier revision.

### Debugging delivery and applications

- First identify the failed stage: source/build/test, image publication/pull, manifest validation, cluster rollout, or application runtime. A valid YAML file can still fail API validation or target the wrong cluster/namespace.
- For a failed rollout, inspect rollout status, Deployment/ReplicaSet conditions, Events, available replicas, image, selector, configuration, and readiness probes.
- If the rollout succeeds but the application is wrong, inspect the running image/version, ConfigMaps/Secrets, Pod logs, Service endpoints, DNS/network path, and application health.
- Debugging is evidence-driven: distinguish a pipeline failure from a Kubernetes control-plane failure and from an application defect.

<p class="back-to-contents"><a href="#contents">Back to contents ↑</a></p>

## 4. Cloud Native Architecture — 12%

### Principles, ecosystem, and community

- **Cloud native** applications use automation, containers, declarative management, resilience, portability, and elastic scaling. They can run in public, private, or hybrid clouds; provider-specific dependencies can reduce portability.
- **Monoliths** are deployed as one unit and can be simpler initially; their components are harder to scale/release independently. **Microservices** are loosely coupled services deployed independently; they enable independent scaling but add network, observability, and distributed-failure complexity.
- **DevOps** is a culture of collaboration between development and operations that supports automation, shorter delivery cycles, and feedback.
- **12-Factor App** principles include externalized configuration, stateless processes, separation of build/release/run, and treating logs as event streams. They are design guidance, not Kubernetes resources.
- **Infrastructure as Code (IaC)** manages infrastructure through declarative, version-controlled definitions instead of manual changes; GitOps applies the same idea to cluster state.
- Containers package an application and its dependencies; orchestration automates running, scaling, and replacing containers. **Serverless** abstracts server management from users (servers still exist underneath); platforms such as **Knative** or **OpenFaaS** run functions on top of Kubernetes.
- **CNCF** (Cloud Native Computing Foundation) provides a neutral home for many open-source cloud native projects. Kubernetes is one part of the ecosystem.
- Recognize project categories and examples: orchestration (Kubernetes), runtimes (`containerd`, `CRI-O`), networking (CNI, Calico/Cilium), storage (CSI), metrics (Prometheus), logs (Fluentd/Fluent Bit), telemetry (OpenTelemetry), proxy/service mesh (Envoy, Istio/Linkerd), GitOps (Argo CD/Flux), and RPC (gRPC).
- A **service mesh** manages service-to-service communication — e.g. mTLS encryption, retries, traffic routing, and telemetry — typically without changing application code, using proxies injected into or alongside Pods. Its control plane configures policy; its data plane forwards traffic.
- **Envoy** is a CNCF proxy used both as an edge/API proxy and as the data-plane proxy in meshes such as Istio. **Istio** is a feature-rich service mesh that uses Envoy. **Linkerd** is a lighter, simpler service mesh with its own purpose-built proxy (it does not use Envoy).
- **SMI (Service Mesh Interface)** was a specification of standard Kubernetes APIs for common mesh features — traffic splitting (useful for canary releases), access control, and traffic metrics — so that tooling could work across mesh implementations. It was a spec, not a mesh itself. The CNCF archived the project in 2023; its use cases moved into the **GAMMA initiative**, which develops service-mesh capabilities within the Gateway API.
- CNCF project maturity levels are Sandbox, Incubating, and Graduated; these are not Kubernetes versions or security ratings. **SIGs** (Special Interest Groups) organize Kubernetes community work by area; the **Steering Committee** oversees the overall project direction. Open-source communities collaborate through usage, issue reporting, review, documentation, and contributions.
- Community collaboration also happens at events: CNCF runs **KubeCon/CloudNativeCon**, and local communities organize **Kubernetes Community Days (KCD)**.
- **Platform engineering** builds internal platforms that let developers self-serve infrastructure; typical cloud native roles or personas include developers, operators, and platform engineers.

### Observability

- **Metrics** are numeric measurements over time; **logs** record events; **traces** follow a request across services. **Alerting** notifies when a condition is met. The signals complement each other.
- **Prometheus** collects/stores metrics using a **pull model** (it scrapes targets); **Grafana** visualizes data; **Fluentd/Fluent Bit** can collect logs; **OpenTelemetry** provides telemetry standards/tools covering metrics, logs, and traces; **Jaeger** is an example distributed-tracing backend.
- The **golden signals** of monitoring are latency, traffic, errors, and saturation — useful for understanding service health.
- **Metrics Server** exposes basic Kubernetes resource metrics such as CPU/memory for HPA; it is not a historical metrics platform like Prometheus.
- **HPA (Horizontal Pod Autoscaler)** adjusts the replica count of a scalable target (commonly a Deployment) to bring observed metrics toward configured targets. It can use CPU, memory, custom, or external metrics; resource metrics commonly come from Metrics Server.
- HPA configuration sets a target (`scaleTargetRef`), `minReplicas`, `maxReplicas`, and one or more metric targets. CPU/memory utilization percentages are measured relative to resource requests, so missing requests can prevent utilization from being calculated. HPA cannot scale a DaemonSet.
- Example: `kubectl autoscale deployment web --cpu-percent=50 --min=1 --max=10`. **VPA** recommends or adjusts container resource requests; **Cluster Autoscaler** adjusts node count. These operate at different layers and may be optional add-ons.
- Observability is the ability to infer system health from telemetry; monitoring and alerts help detect issues but do not replace investigation.

<p class="back-to-contents"><a href="#contents">Back to contents ↑</a></p>

## 5. kubectl Quick Reference

```bash
kubectl config get-contexts
kubectl config set-context --current --namespace=<namespace>
kubectl api-versions
kubectl api-resources
kubectl create deployment web --image=nginx
kubectl expose deployment web --port=80 --target-port=80
kubectl get nodes
kubectl get pods -A -o wide
kubectl get pods -A --field-selector spec.nodeName=<node>
kubectl get deployments,services
kubectl get events -A --sort-by=.metadata.creationTimestamp
kubectl describe pod <pod>
kubectl describe node <node>
kubectl logs <pod> -c <container>
kubectl logs <pod> -c <container> --previous
kubectl exec -it <pod> -c <container> -- sh
kubectl debug -it <pod> --image=busybox
kubectl get services,endpointslices
kubectl top nodes
kubectl top pods
kubectl auth can-i <verb> <resource> -n <namespace>
kubectl scale deployment/web --replicas=3
kubectl rollout status deployment/<name>
kubectl rollout history deployment/<name>
kubectl rollout undo deployment/<name>
kubectl apply -f manifest.yaml
kubectl delete -f manifest.yaml
```

- Use `-n <namespace>` to select a namespace; `-A` lists resources in all namespaces.
- `kubectl api-versions` lists API group versions served by the cluster. `kubectl api-resources` lists resource types, API groups, short names, and whether each is namespaced.
- `kubectl create deployment` creates a Deployment, `expose` creates a Service, and `scale` changes replica count. The same resources can be declared in YAML.
- `kubectl apply -f` applies a manifest. `get`, `describe`, Events, logs, and rollout status are core inspection/debugging tools.
- `kubectl get pods -o wide` shows the node in the NODE column; `--field-selector spec.nodeName=<node>` lists Pods assigned to one node.

<p class="back-to-contents"><a href="#contents">Back to contents ↑</a></p>

## 6. KCNA Exam Signals

### Kubernetes Fundamentals (control plane + podstawy)
- „Mózg klastra, przyjmuje wszystkie żądania API” → **kube-apiserver**
- „Przechowuje stan klastra” → **etcd**
- „Przypisuje Pody do node’ów” → **kube-scheduler**
- „Pilnuje, żeby rzeczywistość = desired state” → **controller manager**
- „Agent na node, uruchamia Pody” → **kubelet**
- „Sieć na node (iptables/ipvs)” → **kube-proxy**
- „Jak runtime komunikuje się z kubeletem?” → **CRI** (containerd / CRI-O)
- „Jak wybrać node na podstawie zasobów + taintów?” → **Scheduler**
- „Etykiety do grupowania i selekcji” → **Labels + Selectors**
- „Logiczna izolacja zasobów” → **Namespace**

### kubectl & konfiguracja
- Plik konfiguracyjny kubectl → **kubeconfig** (nie „config”)
- `kubectl config set-context` → ustawia kontekst (cluster + user + namespace)
- „Deklaratywne vs imperatywne” → **kubectl apply** vs **kubectl create/run**
- „Które Pody są na danym node?” → `kubectl get pods -A -o wide` lub `--field-selector spec.nodeName=<node>`

### Workloads & Controllers
- Deployment **zarządza** ReplicaSetami (nie jest z nimi zamienny)
- DaemonSet → jeden Pod na każdym pasującym node; Job → skończone zadanie z wymaganymi sukcesami; CronJob → tworzy Joby według harmonogramu
- StatefulSet, DaemonSet, Job, CronJob **nie są** Deploymentami
- `strategy: Recreate` → stary Pod jest zabijany **przed** utworzeniem nowego (nawet jeśli nowy ma błędy)
- Static Pods vs DaemonSet → **Static Pods** są zarządzane bezpośrednio przez kubelet (z lokalnych manifestów), bez kontrolera
- „Inicjalizacja przed startem głównego kontenera” → **init container**
- „Dodatkowy kontener w tym samym Podzie” → **sidecar**

### Resources & Scheduling
- `requests.cpu: "5"` → 5 jednostek CPU (1 jednostka = 1 rdzeń fizyczny lub wirtualny)
- Request służy głównie do **schedulingu** (wyboru node’a)
- Limit ogranicza faktyczne zużycie
- „Limit zasobów na namespace” → **ResourceQuota**
- „Domyślne limity dla Podów” → **LimitRange**

### Containerization
- „Standard obrazów i runtime’ów” → **OCI**
- „Runtime używany przez kubelet” → **containerd lub CRI-O** (przez CRI)
- „Gdzie przechowywane są obrazy?” → **registry** (np. Docker Hub, Harbor)
- „Mocniejsza izolacja kontenera” → sandboxed runtime (**gVisor/runsc**, **Kata Containers**) wybierany przez RuntimeClass

### Configuration & Health
- „Sprawdzanie, czy kontener żyje” → **livenessProbe**
- „Czy kontener jest gotowy na ruch” → **readinessProbe**
- „Konfiguracja nieczuła” → **ConfigMap**
- „Konfiguracja czuła” → **Secret**

### Networking & DNS
- „Jak Pody znajdują się po nazwie?” / „service discovery w klastrze” → **CoreDNS**
- Format `<service>.<namespace>.svc.cluster.local` → **CoreDNS**
- Service Types: `ClusterIP` (default/internal), `NodePort` (node IP + port), `LoadBalancer` (external LB), `ExternalName` (DNS CNAME); `clusterIP: None` oznacza headless Service
- „Plugin sieciowy klastra” → **CNI** (Container Network Interface)
- „Ruch z zewnątrz na podstawie hosta/ścieżki” → **Ingress** (wymaga kontrolera)
- „Nowszy standard routingu wejściowego” → **Gateway API**
- „Edge / service proxy” → **Envoy**

### Service Mesh
- „Sidecar + mTLS między serwisami bez zmian w kodzie” → **Service mesh** (Linkerd / Istio)
- „mTLS + golden signals + retries bez zmian w aplikacji” → **Service mesh**
- „Data plane service mesha” → najczęściej **Envoy** (w Istio), ale Linkerd ma własne proxy
- Lekki / prosty service mesh → **Linkerd**
- Cięższy, bardziej rozbudowany → **Istio**
- Linkerd **nie używa** Envoy

### Security
- „Kto z kim może gadać na poziomie sieci?” → **NetworkPolicy**
- „Ograniczenia bezpieczeństwa Podów” → **Pod Security Admission** (Privileged / Baseline / Restricted)
- „Czułe dane (hasła, tokeny)” → **Secret** (domyślnie niezaszyfrowane w etcd!)
- „Szyfrowanie Secretów w etcd” → **EncryptionConfiguration**
- „Tożsamość Poda” → **ServiceAccount**
- „Polityki na poziomie admission” → **OPA / Gatekeeper / Kyverno**

### RBAC & Tożsamość
- `system:authenticated` → każdy zalogowany
- `system:unauthenticated` → anonimowi
- `system:masters` → grupa super-administratorów (domyślnie ma powiązanie z `cluster-admin`)
- `system:discovery` → ClusterRole do odczytu discovery API
- `system:serviceaccount:ns:name` → konkretny ServiceAccount

### Storage
- „Chcę trwałe dane niezależne od życia Poda” → **PersistentVolume (PV)**
- „Żądanie storage przez użytkownika” → **PersistentVolumeClaim (PVC)**
- „Jak dynamicznie tworzyć PV?” → **StorageClass** + provisioner
- „Standard interfejsu storage” → **CSI**
- `volumeBindingMode: WaitForFirstConsumer` → PV tworzony dopiero po zaplanowaniu Poda
- „Tymczasowy dysk w Podzie” → **emptyDir**

### Troubleshooting (sygnały)
- „Pod nie startuje” → `kubectl describe` + Events + Logs
- „Service nie działa” → sprawdź Endpoints + Selectors + NetworkPolicy + CoreDNS
- „PVC w Pending” → brak StorageClass / brak provisionera / WaitForFirstConsumer
- „Tymczasowy kontener do debugowania w działającym Podzie” → **ephemeral container** (`kubectl debug`)

### Application Delivery
- „Pakowanie aplikacji Kubernetes” → **Helm**
- „Nakładki na YAML-e bez szablonów” → **Kustomize**
- „Desired state w Git + automatyczny sync” → **GitOps** (Argo CD / Flux)
- „Stopniowe wdrażanie nowej wersji” → **RollingUpdate** / Canary / Blue-Green
- „Jak cofnąć nieudany deployment?” → **rollback**

### Observability
- „Zbieranie metryk (pull model)” → **Prometheus**
- „Skalowanie liczby replik Poda na podstawie metryk” → **HPA**; wymaga dostępnych metryk i celu min/max replik
- „Skalowanie zasobów Poda” → **VPA** (Vertical Pod Autoscaler)
- „Distributed tracing” → **Jaeger**
- „Standard telemetryczny (metryki + logi + trace)” → **OpenTelemetry**
- „Golden signals (latency, traffic, errors, saturation)” → observability / service mesh / Prometheus

### Cloud Native Architecture & CNCF
- „Funkcje bez zarządzania serwerami” → **Serverless** (Knative / OpenFaaS)
- Poziomy dojrzałości projektów CNCF → **Sandbox → Incubating → Graduated**
- „Kto nadzoruje kierunek Kubernetes?” → **Steering Committee**
- „Grupy tematyczne w Kubernetes” → **SIG** (Special Interest Group)
- „Zasady budowania aplikacji chmurowych” → **12-Factor App**
- „Architektura rozproszona” → **microservices**
- „Infrastruktura jako kod” → **Infrastructure as Code (IaC)**
- „Role w ekosystemie” → **personas** (developer, operator, platform engineer)
- „Lokalne wydarzenia społeczności” → **Kubernetes Community Days (KCD)**; główne konferencje → **KubeCon/CloudNativeCon**

<p class="back-to-contents"><a href="#contents">Back to contents ↑</a></p>
