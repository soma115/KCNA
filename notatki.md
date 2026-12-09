# KCNA — Kubernetes and Cloud Native Associate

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
- **Docker and Kubernetes are not alternatives at the same layer.** Docker tooling can build and run containers; Kubernetes orchestrates containerized workloads across a cluster. Kubernetes can use OCI images without Docker Engine on its nodes.
- A **cluster** contains a control plane and worker nodes. A **Pod** is the smallest deployable and schedulable Kubernetes unit; it usually contains one application container, but may contain closely coupled containers.
- **Control plane:** `kube-apiserver` exposes the Kubernetes API; `etcd` stores cluster API data; `kube-scheduler` selects a node for an unassigned Pod; `kube-controller-manager` runs reconciliation controllers such as Deployment, ReplicaSet, Node, Job, Namespace, and ServiceAccount controllers.
- Controllers watch resources through the API server and act when declared and observed state differ. For example, a Deployment controller creates/updates a ReplicaSet, which maintains the requested number of Pods. The API server does not start containers itself.
- **Worker node:** `kubelet` watches Pods assigned to the node and ensures their containers run; the container runtime (e.g. `containerd` or `CRI-O`) runs them through the Container Runtime Interface (**CRI**). `kube-proxy`, or an equivalent implementation, typically handles Service traffic forwarding.
- **`cloud-controller-manager`** contains cloud-provider-specific control loops, such as node lifecycle, routes, or load balancers. It may be absent in local or bare-metal clusters.
- **CoreDNS** is a common cluster add-on for DNS-based Service discovery, not a core control-plane component.
- Components communicate through the Kubernetes API. The scheduler places unassigned Pods; it does not move already-running Pods. The kubelet runs assigned Pods; it does not choose their nodes.
- API requests pass through authentication, authorization, and applicable admission/validation. Accepted state changes are persisted through the API server to etcd; users and ordinary components do not write directly to etcd.

### Objects and workloads

- A typical object has `apiVersion`, `kind`, `metadata`, and `spec`; `status` reports observed state. YAML documents can contain multiple objects separated by `---`.
- **Namespace** groups namespaced resources but is not, by itself, a security boundary. `Node`, `Namespace`, and `PersistentVolume` are cluster-scoped; `Pod`, `Service`, and `Deployment` are namespaced.
- **Labels** identify/select objects; **selectors** match labels. **Annotations** hold descriptive metadata and are not used for selection.
- **Deployment** manages ReplicaSets and rollout of interchangeable replicas. **ReplicaSet** maintains a target Pod count. **StatefulSet** provides stable identity and can create a PVC per replica. **DaemonSet** runs Pods on selected nodes. **Job** runs work to completion; **CronJob** creates Jobs on a schedule.
- **ConfigMap** stores non-sensitive configuration; **Secret** stores sensitive values. Environment variables sourced from either are not refreshed inside a running process; restart the process/Pod to pick up changed values.
- Typical ownership: `Deployment → ReplicaSet → Pod`. Usually manage the Deployment rather than creating its ReplicaSet directly.
- **Init container** runs to completion before application containers. A **sidecar** is an additional container that supports the main application. Containers in one Pod share a network identity/port space and can share volumes; they can communicate over `localhost`.

### Containerization and images

- An **image** is an immutable template; a **container** is a running instance of an image. Images are stored in registries. A tag can be moved; a digest identifies image content.
- Images use layers. A typical delivery flow builds an image, tags it, pushes it to a registry, and lets a node pull it.
- `imagePullPolicy` controls when Kubernetes asks the runtime to pull an image. `imagePullSecrets` can provide credentials for private registries. A wrong tag, missing image, or denied access can cause `ErrImagePull` / `ImagePullBackOff`.
- **OCI** defines open container image and runtime standards. **CRI** is the Kubernetes-to-runtime interface; Docker Engine is not required on Kubernetes nodes (the in-tree dockershim was removed).
- Containers share the host kernel while using operating-system isolation; a virtual machine runs a separate guest operating system. A container is not a full VM.

### Administration and scheduling

- `kubectl` uses the current **kubeconfig context**, which selects a cluster, user, and optionally a default namespace. Check the context before making changes.
- **Declarative** workflow: describe the desired objects in manifests and use `kubectl apply`. **Imperative** workflow: issue a direct command such as `kubectl create`. Manifests are repeatable and can be version-controlled.
- Common manifest fields: `apiVersion`, `kind`, `metadata`, and `spec`. Use `kubectl explain` for field documentation; `kubectl diff -f` previews changes.
- **Requests** reserve the resources used for scheduling decisions. **Limits** cap runtime use. CPU use above a limit is throttled; exceeding a memory limit can result in `OOMKilled`.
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
- Deployment `spec.selector.matchLabels` must match `spec.template.metadata.labels`.

## 2. Container Orchestration — 28%

### Networking

- Each Pod has a cluster IP. Containers in a Pod share the network namespace; Pod-to-Pod connectivity is provided by the network implementation. **CNI** is the Container Network Interface used by network plugins.
- A **Service** provides stable discovery/access to a changing set of Pods selected by labels. Matching backends are represented by **EndpointSlices**; unready Pods are normally excluded from Service traffic.
- Service `port` is where clients connect; `targetPort` is the backend application port.
- `ClusterIP` is the default internal Service type; `NodePort` exposes a port on nodes; `LoadBalancer` requests an environment-provided load balancer; `ExternalName` maps a Service name to an external DNS name. A headless Service (`clusterIP: None`) has no virtual IP and can return endpoint addresses through DNS.
- CoreDNS provides cluster DNS. A Service name is commonly `<service>.<namespace>.svc.cluster.local`; a client in the same namespace can often use just `<service>`.
- **Ingress** describes HTTP/HTTPS routing rules to Services and requires an Ingress Controller to implement them. **Gateway API** is a newer, more expressive routing API and also requires a controller/implementation.
- **NetworkPolicy** defines allowed ingress and/or egress traffic for selected Pods. Enforcement depends on the CNI plugin.
- Keep the plugin interfaces distinct: **CNI** = networking, **CRI** = container runtime, **CSI** = storage.

### Security

- **Authentication** identifies a client; **authorization** checks whether it may perform an action; **admission** can validate or mutate a request before it is stored.
- **RBAC:** `Role` / `ClusterRole` define permissions; `RoleBinding` / `ClusterRoleBinding` grant them to users, groups, or ServiceAccounts. `Role` and `RoleBinding` are namespace-scoped; cluster roles/bindings can grant cluster-wide permissions. A role alone grants nothing without a binding.
- Use least privilege. A **ServiceAccount** is an identity used by a Pod to access the API.
- **SecurityContext** controls settings such as UID, Linux capabilities, privilege escalation, and a read-only root filesystem. Prefer non-root and avoid privileged containers unless needed.
- A **Secret** is not encrypted just because its value is Base64-encoded. Restrict access with RBAC; encryption at rest in etcd depends on cluster configuration.
- **Pod Security Standards** define `Privileged`, `Baseline`, and `Restricted` profiles, from least to most restrictive.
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

Useful diagnostic commands:

```bash
kubectl get pods -A -o wide
kubectl describe pod <pod> -n <namespace>
kubectl get events -n <namespace> --sort-by=.metadata.creationTimestamp
kubectl logs <pod> -c <container> -n <namespace>
kubectl logs <pod> -c <container> --previous -n <namespace>
kubectl exec -it <pod> -c <container> -n <namespace> -- sh
kubectl get services,endpointslices -n <namespace>
kubectl describe node <node>
kubectl top pods -n <namespace>
kubectl auth can-i <verb> <resource> -n <namespace>
```

`kubectl logs --previous` shows the previous terminated container instance. `kubectl exec` requires a running container and the requested executable to exist in its image. `kubectl top` requires a metrics source, commonly Metrics Server. `kubectl auth can-i` checks the caller's authorization; it does not test network access or application health.

### Storage

- A **Volume** is mounted into containers. `emptyDir` is temporary and is removed with the Pod; containers in that Pod can share it. ConfigMaps and Secrets can also be mounted as files.
- **PersistentVolume (PV)** is a storage resource; **PersistentVolumeClaim (PVC)** is a request used by a Pod; **StorageClass** describes dynamic provisioning.
- A PVC binds to a suitable PV or triggers provisioning through its StorageClass. Pods reference PVCs rather than provider-specific storage directly.
- Common access modes include `ReadWriteOnce`, `ReadOnlyMany`, and `ReadWriteMany`; support depends on the storage driver. They are not application-level write locks.
- A PV reclaim policy controls what happens to storage after its claim is released. Deleting a Pod normally does not delete its PVC.
- **CSI** is the Container Storage Interface. A StatefulSet can create a separate PVC for each replica with `volumeClaimTemplates`.

## 3. Cloud Native Application Delivery — 16%

- **CI (Continuous Integration)** automates integration, testing, and often building an artifact/image. **CD (Continuous Delivery/Deployment)** automates preparing or deploying changes.
- Typical flow: source code → tests/build → versioned image → container registry → deployment. Build an image once and promote that artifact; keep environment configuration separate, e.g. in ConfigMaps/Secrets.
- **GitOps** stores desired state in Git. A controller such as Argo CD or Flux compares the repository with cluster state and reconciles differences. CI commonly builds/tests; the GitOps controller deploys the declared state.
- **Helm** packages Kubernetes resources in charts (templates, values, and metadata); an installed chart instance is a release.
- **Kustomize** customizes base manifests using overlays without a templating language; it can be used with `kubectl apply -k`.
- **RollingUpdate** gradually replaces Pods; **Recreate** removes old replicas before creating new ones. **Blue/green** switches between two environments; **canary** sends a portion of traffic to a new version before full rollout.
- Deployments keep rollout revisions. `kubectl rollout status` follows progress; `history` shows revisions; `undo` rolls back.

### Debugging delivery and applications

- First identify the failed stage: source/build/test, image publication/pull, manifest validation, cluster rollout, or application runtime. A valid YAML file can still fail API validation or target the wrong cluster/namespace.
- For a failed rollout, inspect rollout status, Deployment/ReplicaSet conditions, Events, available replicas, image, selector, configuration, and readiness probes.
- If the rollout succeeds but the application is wrong, inspect the running image/version, ConfigMaps/Secrets, Pod logs, Service endpoints, DNS/network path, and application health.
- Debugging is evidence-driven: distinguish a pipeline failure from a Kubernetes control-plane failure and from an application defect.

## 4. Cloud Native Architecture — 12%

### Principles, ecosystem, and community

- **Cloud native** applications use automation, containers, declarative management, resilience, portability, and elastic scaling. They can run in public, private, or hybrid clouds; provider-specific dependencies can reduce portability.
- **Monoliths** are deployed as one unit and can be simpler initially; their components are harder to scale/release independently. **Microservices** are loosely coupled services deployed independently; they enable independent scaling but add network, observability, and distributed-failure complexity.
- **DevOps** is a culture of collaboration between development and operations that supports automation, shorter delivery cycles, and feedback.
- **12-Factor App** principles include externalized configuration, stateless processes, separation of build/release/run, and treating logs as event streams. They are design guidance, not Kubernetes resources.
- Containers package an application and its dependencies; orchestration automates running, scaling, and replacing containers. **Serverless** abstracts server management from users; servers still exist underneath.
- **CNCF** (Cloud Native Computing Foundation) provides a neutral home for many open-source cloud native projects. Kubernetes is one part of the ecosystem.
- Recognize project categories and examples: orchestration (Kubernetes), runtimes (`containerd`, `CRI-O`), networking (CNI, Calico/Cilium), storage (CSI), metrics (Prometheus), logs (Fluentd/Fluent Bit), telemetry (OpenTelemetry), proxy/service mesh (Envoy, Istio/Linkerd), GitOps (Argo CD/Flux), and RPC (gRPC).
- A **service mesh** manages service-to-service communication, e.g. routing, mTLS, retries, and telemetry. Its control plane configures policy; its data plane forwards traffic, often through proxies.
- CNCF project maturity levels are Sandbox, Incubating, and Graduated; these are not Kubernetes versions or security ratings. **SIGs** (Special Interest Groups) organize Kubernetes community work by area. Open-source communities collaborate through usage, issue reporting, review, documentation, and contributions.

### Observability

- **Metrics** are numeric measurements over time; **logs** record events; **traces** follow a request across services. **Alerting** notifies when a condition is met. The signals complement each other.
- **Prometheus** collects/stores metrics; **Grafana** visualizes data; **Fluentd/Fluent Bit** can collect logs; **OpenTelemetry** provides telemetry standards/tools; **Jaeger** is an example tracing backend.
- **Metrics Server** exposes basic Kubernetes resource metrics such as CPU/memory for HPA; it is not a historical metrics platform like Prometheus.
- **HPA** scales replica count from metrics. **VPA** recommends or adjusts container resource requests; **Cluster Autoscaler** adjusts node count. These operate at different layers and may be optional add-ons.
- Observability is the ability to infer system health from telemetry; monitoring and alerts help detect issues but do not replace investigation.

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

- Use `-n <namespace>` to select a namespace; `-A` lists resources in all namespaces.
- `kubectl api-versions` lists API group versions served by the cluster. `kubectl api-resources` lists resource types, API groups, short names, and whether each is namespaced.
- `kubectl create deployment` creates a Deployment, `expose` creates a Service, and `scale` changes replica count. The same resources can be declared in YAML.
- `kubectl apply -f` applies a manifest. `get`, `describe`, Events, logs, and rollout status are core inspection/debugging tools.
