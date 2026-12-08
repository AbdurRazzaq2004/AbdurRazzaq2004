<!--
  Every visual on this page is an SVG generated in this repository; there are no third-party widgets.
  assets/*.svg      designed cards, built by scripts/static_cards.py from scripts/data/profile.json
  output branch     daily cards (activity, heatmap, languages, open source, journey, snake), built by
                    .github/workflows/profile-update.yml with scripts/live_cards.py
-->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/hero-dark.svg">
  <img alt="Abdur Razzaq, DevSecOps Engineer: Kubernetes, secure CI/CD, AWS and on-prem, MLOps in practice. A terminal shows a Helm render diffed against live, an RBAC check that answers no, a full image scan and a test alert that fires, then resolves." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/hero-light.svg" width="100%">
</picture>

<p align="center">
  <a href="https://www.linkedin.com/in/abdurrazzaq04/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/button-dark.svg">
      <img alt="Connect on LinkedIn" src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/button-light.svg" width="300">
    </picture>
  </a>
</p>

## About me

I am a DevSecOps engineer at **Golden Gate Innovations**. I build, secure and run Kubernetes platforms end to end:
highly available clusters on AWS and on bare metal, GitOps delivery with Argo CD, CI/CD with security gates, secrets
in Vault, hardening, observability and GPU nodes. I led the build of a 14-node cluster on AWS, moved a development
platform from AWS to our own server in 10 days, and built a staging cluster entirely as code. Alongside this work I
practise MLOps continuously, hands-on with GPU nodes, model serving, fine-tuning and evaluation, and keep learning
as I go.

Before that I ran production infrastructure on AWS, Azure and Huawei Cloud at **AntonX**, and built AWS infrastructure
and delivery pipelines at **VisionBotix**.

## How I work

1. **Research.** Before I change anything, I learn how the system behaves today, what depends on it and how the
   tools involved really work.
2. **Plan.** I write the plan down first: the steps, their order, what done looks like and how to undo each step.
3. **Measure the risk.** For each step I weigh what could break, who it would affect and how likely it is, and I
   reduce the biggest risks before I start.
4. **Execute.** I carry out the plan step by step, check each step before the next, and stop the moment something
   does not match the plan.

## Impact

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/impact-dark.svg">
  <img alt="Impact in numbers: CI pipeline time cut by 65 percent at AntonX; service-account token findings from 41 to 0, rolled out with no restarts; every VM and the cluster rebuilt from code in about 3 hours after a power cut; firing alerts from 37 to 4 after a 10-day silent alerting outage was fixed." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/impact-light.svg" width="100%">
</picture>

## Real problems I solved

Four problems most teams run into sooner or later: how I fixed each one, and what keeps it from coming back.

<details>
<summary><b>Slow CI pipelines</b>: pipeline time cut by 65%, with security gates added</summary>
<br>

- **Problem:** at AntonX, every change waited on slow CI runs. Jobs that did not depend on each other ran one after
  another, and each run downloaded all of its dependencies again.
- **What I did:** restructured the GitHub Actions workflows so that independent jobs run in parallel, and cached
  dependencies between runs.
- **Permanent fix:** both changes live in the workflow files, so every run gets them. In the same pipelines I added
  SonarQube quality gates and Trivy and OWASP Dependency-Check scans, so every run also checks code quality and known
  vulnerabilities.
- **Result:** CI pipeline time down 65%.

</details>

<details>
<summary><b>Workloads with more access than they need</b>: 41 token findings to 0, and an autoscaler cut off from Secrets</summary>
<br>

- **Problem:** SonarQube flagged 41 pod specs that mounted a Kubernetes API token, though most of those workloads
  never call the API. Separately, the rendered Helm chart of the KEDA autoscaler still let it read any Secret in the
  cluster by name, even with the chart's `restrict.secret` option switched on.
- **What I did:** used live RBAC data to find which workloads really call the API, and added
  `automountServiceAccountToken: false` to every pod spec that does not. Every chart was compared before and after,
  for every environment: the only change was that one line. In KEDA's chart, a second default (`scaledRefKinds`)
  grants `get` on every resource kind, Secrets included. I turned it off and moved KEDA's certificates to cert-manager.
- **Permanent fix:** KEDA's deploy playbook now checks the rendered chart and fails if any ClusterRole grants a
  wildcard, Secret access or webhook rights, so a chart upgrade cannot quietly bring them back. The three workloads
  that really need a token are accepted in SonarQube with a written reason.
- **Result:** token findings from 41 to 0. The 18 Deployments managed by Argo CD rolled out and were ready in 6
  minutes with no restarts, and `kubectl auth can-i get secrets` answers `no` for KEDA.

</details>

<details>
<summary><b>A power cut took every VM down</b>: rebuilt from code in about 3 hours, then hardened against the next one</summary>
<br>

- **Problem:** a series of power cuts gave our bare-metal server three unclean boots, and then the file system that
  held every VM disk would no longer mount. No VM could start, so the whole development platform was down.
- **What I did:** took an LVM snapshot first, so that the destructive repair could be undone. The repair recovered
  the files, but the guests had lost recent writes and all three etcd databases were broken, so I rebuilt every VM
  and the cluster from our scripts and playbooks.
- **Permanent fix:** moved the VM store to ext4 with a file-system check at boot. After a boot, the VMs now start in
  order (load balancer and control planes first, then the rest), and an hourly health check tries once to heal a
  NotReady node and raises an alert. Guests shut down cleanly in about 25 seconds, etcd is snapshotted every hour,
  and power events are logged through IPMI.
- **Result:** the whole platform was back in about 3 hours, fully automated. A test reboot the next day came back
  healthy on its own.

</details>

<details>
<summary><b>Alerts went nowhere for 10 days</b>: fixed, and now the silence itself raises an alarm</summary>
<br>

- **Problem:** for 10 days no alert reached anyone. Nothing watched the alerting path itself, so the silence raised
  no alarm.
- **What I did:** traced it to two faults. Critical and warning alerts were routed to an e-mail path that no longer
  worked, and an orphaned configuration object, rejected by the operator, had frozen the generated routing. I moved
  routing to the team chat and removed the orphan.
- **Permanent fix:** added dead-man switches: a heartbeat alert that must keep reaching a check outside the cluster,
  so if Prometheus or Alertmanager stops, the missing heartbeat raises the alarm. Alerts were tested to fire and to
  clear.
- **Result:** alerts reach the team again, and firing alerts went from 37 to 4 once the false positives were
  removed.

</details>

## CI/CD

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/pipeline-dark.svg">
  <img alt="Pipeline: pull request on self-hosted ARC runners, secret scan with Gitleaks, quality gate with SonarQube, vulnerability scan with Trivy, image push to Harbor, promotion by pull request, deploy with Argo CD, then a check on the live system after the rollout. The three scans are gates that fail the build." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/pipeline-light.svg" width="100%">
</picture>

- Moved delivery to Argo CD, from 2 to 12 applications and 42 Helm releases, with image promotion by pull request.
- Run GitHub Actions on self-hosted, autoscaling runners (ARC) inside Kubernetes.
- Audited 113 workflow files, then moved CI to SHA-pinned reusable workflows with Gitleaks, Trivy and SonarQube gates.

## Security

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/security-dark.svg">
  <img alt="Security in layers, outer to inner: host firewall, mTLS mesh, NetworkPolicy, admission policy and RBAC, with secrets in Vault at the core. Checklist: all application secrets in Vault, synced by External Secrets; Pod Security Admission and NetworkPolicy enforced namespace by namespace with zero downtime; host firewalls and audit logging on 13 hosts; least privilege enforced at admission; security gates in shared CI workflows; CIS benchmarks, a security assessment and a Kali pentest." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/security-light.svg" width="100%">
</picture>

- Moved all application secrets into HashiCorp Vault, delivered to workloads by External Secrets Operator.
- Enforced Pod Security Admission, NetworkPolicies, audit logging and host firewalls on 13 hosts with zero downtime.
  Each firewall rollout ran behind a per-host dead-man switch that rolls back on its own if I lose access.
- Least privilege through RBAC plus ValidatingAdmissionPolicy, for example a developer who can exec only into their own pods. Admission
  rules are type-checked on deploy and tested with a 14-case server-side dry-run matrix.
- DAST with OWASP ZAP over 15 web targets: findings counted by alert type, and a per-target gate that reports a
  scan which saw nothing as failed, not clean.
- Self-hosted the team's tools (Nextcloud Talk, Rocket.Chat, Plane) with TLS, tested backups and closed sign-up. On
  the Nextcloud copy I moved from AWS to our own host, I enforced TOTP two-factor sign-in and, before publishing its
  TURN port, proved with a TURN client that the call relay refuses internal addresses.

## Kubernetes

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/k8s-dark.svg">
  <img alt="Dev platform moved from AWS to our own bare metal in 10 days: 14 EC2 nodes retired; a Dell R740 running 16 KVM VMs and a 12-node HA RKE2 cluster (three control-plane nodes, app, data, monitoring and CI runner nodes), cut over through Argo CD with zero pod restarts. Later an A100 GPU worker joined. Staging: a 6-node HA cluster upgraded from v1.28 to v1.32 in four verified hops." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/k8s-light.svg" width="100%">
</picture>

- Led the build of a highly available RKE2 cluster on AWS (14 nodes, including GPU and CI pools) and the data services
  on it in two weeks: PostgreSQL with PgBouncer, Kafka (Strimzi), Flink, Spark, Iceberg, ClickHouse, Qdrant, Neo4j, Redis
  and MinIO.
- Moved the dev environment from AWS to our own bare metal in 10 days: 16 KVM VMs, a 12-node HA RKE2 cluster and
  about 26 platform services, sized from measured AWS usage and cut over through Argo CD with zero pod restarts.
  Later passed an A100 through to a VM that joined the cluster as a GPU worker.
- Built a 6-node HA staging cluster entirely as code (Ansible, Helm, Argo CD, TrueNAS iSCSI storage), wrote its
  upgrade path, upgraded it from v1.28 to v1.32 in four verified hops, and rolled out Istio ambient mesh canary-first.

<details>
<summary><b>Lessons from running these clusters</b></summary>
<br>

- A ConfigMap mounted with `subPath` never receives updates. Helm and the rollout both go green while the container
  keeps the old file.
- In a Helm template, `| default` treats an empty string as missing.
- A DaemonSet change can apply cleanly and still reach zero pods: with nodes powered off, the rollout sat at
  `updated=0`. Check the updated count, not the object.
- `runAsNonRoot` needs a numeric UID; a named `USER` is refused.
- seccomp `RuntimeDefault` on Argo CD looked healthy at 87 seconds and had 29 restarts hours later, on 1-second probe
  timeouts. Verify after a soak, not right after the rollout.
- The scheduler counts requests, not usage. A new memory limit kills a process for what it buffers, not what it
  averages.
- An AWS SSM command that your client gave up on keeps running on the host.
- An nftables `accept` ends only its own table; a `drop` in any table is final.
- A backup file left inside a `conf.d` directory gets loaded as configuration.
- Retention is wall-clock: days the system is switched off still count.
- A ValidatingAdmissionPolicy expression that fails to evaluate counts exactly like a violation.

</details>

## MLOps

I practise MLOps continuously alongside my DevSecOps work, and keep learning on real GPU infrastructure.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/mlops-dark.svg">
  <img alt="MLOps, in practice: a loop around A100 and L4 GPU nodes: data with DVC, fine-tuning with QLoRA and Unsloth, evaluation with paired significance tests, tracking with MLflow, serving with Triton and an OpenAI-compatible API, observing with Evidently, Langfuse and Prometheus. What I learned: a result needs a baseline, one change per run and a paired test; a headless GPU driver can leave out a library the workload needs; size from a busy window of real usage; serving cost is part of the design." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/mlops-light.svg" width="100%">
</picture>

- GPU nodes in Kubernetes: L4 time-slicing on AWS, and an A100 passed through to a VM worker on bare metal, with the
  NVIDIA runtime class and Triton Inference Server.
- An on-prem ML toolchain I set up: an OpenAI-compatible model API with per-user keys, a fine-tuning workspace with
  Unsloth, and MLflow, Evidently, DVC and Langfuse.
- Fine-tuning practice with an ML team: QLoRA with a measured baseline, one change per run and paired significance
  tests before a result counts. I also priced 3-year serving options for a model.

## Open source

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/output/oss-dark.svg">
  <img alt="My pull requests to Nextcloud Talk with their current status, updated daily." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/output/oss-light.svg" width="100%">
</picture>

While running the team's self-hosted Nextcloud Talk, I traced dropped calls to the WebRTC client, patched it, measured
reconnects after a network drop fall from up to 16.7 seconds to about 1 second, and sent the fixes upstream as five
pull requests: reconnect throttling, fresh TURN credentials, audio resume, media detection and failed room joins.
[See them on GitHub](https://github.com/nextcloud/spreed/pulls?q=is%3Apr+author%3AAbdurRazzaq2004).

## Projects

| Public repository | What it is |
|---|---|
| [DevSecOps-Project](https://github.com/AbdurRazzaq2004/DevSecOps-Project) | Final-year project: an end-to-end DevSecOps pipeline with Terraform, Ansible, Jenkins, Docker, EKS, Argo CD, Trivy and SonarQube |
| [My-Terraform-Work](https://github.com/AbdurRazzaq2004/My-Terraform-Work) | Terraform on AWS and Azure: 9 lessons, 4 projects and 34 reusable modules |
| [Deployment-Automation-Agent](https://github.com/AbdurRazzaq2004/Deployment-Automation-Agent) | Deploys a web app from its GitHub repository to a Linux server with one command |
| [Deploy-Cloud-Native-Monitoring-Application-on-Kubernetes](https://github.com/AbdurRazzaq2004/Deploy-Cloud-Native-Monitoring-Application-on-Kubernetes) | A Python Flask monitoring app, containerized and deployed on AWS EKS |
| [Wazuh-Security-Platform](https://github.com/AbdurRazzaq2004/Wazuh-Security-Platform) | Documentation and lab guide for the Wazuh XDR and SIEM platform |
| [HashiCorp-Vault-Notes-nd-Demos](https://github.com/AbdurRazzaq2004/HashiCorp-Vault-Notes-nd-Demos) | Notes and labs for the HashiCorp Certified Vault Associate exam, module by module |
| [Kubernetes-Project](https://github.com/AbdurRazzaq2004/Kubernetes-Project) and [Docker-Projects](https://github.com/AbdurRazzaq2004/Docker-Projects) | My Kubernetes and Docker labs and projects |

## Journey

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/output/journey-dark.svg">
  <img alt="Timeline: BS Computer Science at KUST, 2021 to 2025; DevOps Engineer at VisionBotix, April 2024 to April 2025; DevOps Engineer at AntonX, October 2025 to April 2026; DevSecOps Engineer at Golden Gate Innovations since April 2026. Milestones: AWS Cloud Quest badges in 2023, dev platform moved to our own server in October 2026, five pull requests to Nextcloud Talk in November 2026." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/output/journey-light.svg" width="100%">
</picture>

- **Golden Gate Innovations**, DevSecOps Engineer, April 2026 to now
- **AntonX**, DevOps Engineer, October 2025 to April 2026
- **VisionBotix**, DevOps Engineer, April 2024 to April 2025
- **BS Computer Science**, Kohat University of Science & Technology (KUST), 2021 to 2025
- **Badges:** AWS Cloud Quest: Solutions Architect (November 2023), AWS Cloud Quest: Cloud Practitioner (April 2023)
- **Learning now:** applied ML for MLOps: QLoRA fine-tuning, model evaluation and LLM serving with vLLM

## Toolbox

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/stack-dark.svg">
  <img alt="Toolbox. Kubernetes: RKE2, Amazon EKS, Azure AKS, Helm, Istio ambient, Docker, containerd. Cloud and metal: AWS, Azure, Huawei Cloud, Ubuntu, KVM and libvirt, PowerEdge, TrueNAS and ZFS, NVIDIA A100 and L4. Delivery: GitHub Actions, GitLab CE, Argo CD, Jenkins, Harbor, SonarQube. Automation: Ansible, Terraform, CloudFormation, Bash, Python, Git. Security: Vault, External Secrets, Trivy, Gitleaks, Semgrep, kube-bench, Kali Linux, Keycloak, Authelia. Networking: HAProxy, Keepalived, WireGuard, nftables, cert-manager. Observability: Prometheus, Grafana, Loki, OpenTelemetry, Jaeger. Data and MLOps: Kafka, Flink, Spark, PostgreSQL, ClickHouse, Qdrant, Neo4j, MinIO, Redis, MLflow, DVC and Triton." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/stack-light.svg" width="100%">
</picture>

## GitHub activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/output/snake-dark.svg">
  <img alt="A snake eating my contribution grid, regenerated daily." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/output/snake-light.svg" width="100%">
</picture>

<sub>Every card on this page is an SVG I generate in this repository, with no third-party widgets. The open-source
card, the journey timeline and the snake are rebuilt every day by a GitHub Action that uses only the repository's
own token.</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/footer-dark.svg">
  <img alt="Research it. Plan it. Measure the risk. Then ship it." src="https://raw.githubusercontent.com/AbdurRazzaq2004/AbdurRazzaq2004/main/assets/footer-light.svg" width="100%">
</picture>
