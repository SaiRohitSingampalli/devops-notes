# Source index and review record

[Home](../README.md) · [Current checks](CURRENT-STATUS.md)

## How sources were used

Version-sensitive claims were checked against official project, vendor, and standards pages during preparation, most recently on 2026-12-04; [CURRENT-STATUS.md](CURRENT-STATUS.md) lists them. The table below collects every reference from the chapters, with the chapters that cite it.

These are primary sources for further reading. Listing a page does not mean every page was read in full or that every link was tested recently. The explanations, examples, comparisons, and recommendations in the chapters are original writing, and no vendor endorsement is implied.

## Reference map

| Source | Related chapters |
|---|---|
| [The Twelve-Factor App](https://12factor.net/) | [42](../topics/42-migration-modernization/README.md) |
| [The Twelve-Factor App: config](https://12factor.net/config) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [Architecture decision records](https://adr.github.io/) | [35](../topics/35-system-design-architecture/README.md) |
| [Apache Airflow: best practices](https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html) | [49](../topics/49-dataops-pipelines/README.md) |
| [Argo CD documentation](https://argo-cd.readthedocs.io/en/stable/) | [15](../topics/15-gitops/README.md) |
| [Argo CD: ApplicationSet](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/) | [15](../topics/15-gitops/README.md) |
| [Argo CD: security considerations](https://argo-cd.readthedocs.io/en/stable/operator-manual/security/) | [15](../topics/15-gitops/README.md) |
| [Argo CD: automated sync policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) | [15](../topics/15-gitops/README.md) |
| [Argo CD: sync phases and waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/) | [15](../topics/15-gitops/README.md) |
| [Argo Rollouts concepts](https://argo-rollouts.readthedocs.io/en/stable/concepts/) | [14](../topics/14-release-engineering/README.md) |
| [Argo Rollouts analysis](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/) | [14](../topics/14-release-engineering/README.md) |
| [MITRE ATT&CK](https://attack.mitre.org/) | [57](../topics/57-security-operations-incident-response/README.md) |
| [Amazon Builders' Library: making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [AWS shared responsibility model](https://aws.amazon.com/compliance/shared-responsibility-model/) | [18](../topics/18-cloud-architecture/README.md), [19](../topics/19-aws/README.md) |
| [AWS Lambda durable functions](https://aws.amazon.com/lambda/lambda-durable-functions/) | [37](../topics/37-serverless-event-driven/README.md) |
| [AWS: summary of the October 2025 DynamoDB service disruption in us-east-1](https://aws.amazon.com/message/101925/) | [46](../topics/46-multiregion-edge/README.md) |
| [Backstage: catalog descriptor format](https://backstage.io/docs/features/software-catalog/descriptor-format/) | [34](../topics/34-platform-engineering/README.md) |
| [Backstage: software templates](https://backstage.io/docs/features/software-templates/) | [34](../topics/34-platform-engineering/README.md), [45](../topics/45-developer-experience/README.md) |
| [The Kubebuilder book](https://book.kubebuilder.io/) | [54](../topics/54-kubernetes-operators-crds/README.md) |
| [bpftrace](https://bpftrace.org/) | [59](../topics/59-linux-performance-tuning/README.md) |
| [AWS Builders' Library: automating safe, hands-off deployments](https://builder.aws.com/content/3ErTKQOTKc5NIw031UePBPxTQ6I/automating-safe-hands-off-deployments) | [14](../topics/14-release-engineering/README.md) |
| [AWS Builders' Library: timeouts, retries, and backoff with jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter) | [05](../topics/05-scripting-automation/README.md), [30](../topics/30-resilience-disaster-recovery/README.md) |
| [AWS Builder Center: static stability using Availability Zones](https://builder.aws.com/content/3K9SiqiJ369TGkkGzqPM95BuYWI/static-stability-using-availability-zones) | [46](../topics/46-multiregion-edge/README.md) |
| [The C4 model](https://c4model.com/) | [35](../topics/35-system-design-architecture/README.md) |
| [CA/Browser Forum ballot SC-081v3](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/) | [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [cert-manager documentation](https://cert-manager.io/docs/) | [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [cert-manager 1.18 release notes](https://cert-manager.io/docs/releases/release-notes/release-notes-1.18/) | [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [Chaos Mesh documentation](https://chaos-mesh.org/docs/) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) | [22](../topics/22-iam-secrets/README.md) |
| [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) | [22](../topics/22-iam-secrets/README.md), [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [Google Cloud: disaster recovery planning guide](https://cloud.google.com/architecture/dr-scenarios-planning-guide) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework) | [18](../topics/18-cloud-architecture/README.md), [21](../topics/21-google-cloud/README.md) |
| [Google Cloud: shared responsibilities and shared fate](https://cloud.google.com/architecture/framework/security/shared-responsibility-shared-fate) | [18](../topics/18-cloud-architecture/README.md) |
| [Google Cloud enterprise foundations blueprint](https://cloud.google.com/architecture/security-foundations) | [18](../topics/18-cloud-architecture/README.md) |
| [Google: BeyondCorp](https://cloud.google.com/beyondcorp) | [56](../topics/56-network-security-zero-trust/README.md) |
| [CloudEvents specification](https://cloudevents.io/) | [37](../topics/37-serverless-event-driven/README.md) |
| [cloud-init documentation](https://cloudinit.readthedocs.io/en/latest/) | [17](../topics/17-ansible-packer/README.md) |
| [CloudNativePG](https://cloudnative-pg.io/documentation/current/) | [32](../topics/32-databases-data-reliability/README.md) |
| [Cluster API](https://cluster-api.sigs.k8s.io/) | [09](../topics/09-kubernetes-production/README.md) |
| [Michael Nygard: documenting architecture decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) | [35](../topics/35-system-design-architecture/README.md) |
| [Development Containers specification](https://containers.dev/) | [45](../topics/45-developer-experience/README.md) |
| [Continuous Delivery (Jez Humble)](https://continuousdelivery.com/) | [01](../topics/01-devops-culture/README.md) |
| [Copier: updating projects from templates](https://copier.readthedocs.io/en/stable/updating/) | [34](../topics/34-platform-engineering/README.md) |
| [OWASP Core Rule Set](https://coreruleset.org/docs/) | [56](../topics/56-network-security-zero-trust/README.md) |
| [NIST Secure Software Development Framework](https://csrc.nist.gov/Projects/ssdf) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [NIST SSDF publications](https://csrc.nist.gov/Projects/ssdf/publications) | [24](../topics/24-policy-security-governance/README.md) |
| [NIST post-quantum cryptography standards](https://csrc.nist.gov/projects/post-quantum-cryptography) | [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [NIST SP 800-145: The NIST definition of cloud computing](https://csrc.nist.gov/pubs/sp/800/145/final) | [18](../topics/18-cloud-architecture/README.md) |
| [NIST SP 800-207: Zero Trust Architecture](https://csrc.nist.gov/pubs/sp/800/207/final) | [56](../topics/56-network-security-zero-trust/README.md) |
| [NIST SP 800-218A: secure software development practices for generative AI](https://csrc.nist.gov/pubs/sp/800/218/a/final) | [41](../topics/41-ai-assisted-operations/README.md) |
| [NIST SP 800-57 Part 1: Recommendation for key management](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) | [22](../topics/22-iam-secrets/README.md) |
| [NIST SP 800-61 Rev. 3: incident response recommendations](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | [29](../topics/29-incidents-oncall/README.md), [57](../topics/57-security-operations-incident-response/README.md) |
| [NIST SP 800-63B-4: Authentication and authenticator management](https://csrc.nist.gov/pubs/sp/800/63/b/4/final) | [22](../topics/22-iam-secrets/README.md) |
| [CycloneDX](https://cyclonedx.org/) | [06](../topics/06-builds-artifacts-dependencies/README.md), [23](../topics/23-devsecops-supply-chain/README.md) |
| [Debezium documentation](https://debezium.io/documentation/) | [33](../topics/33-distributed-systems-messaging/README.md), [42](../topics/42-migration-modernization/README.md) |
| [MySQL: InnoDB transaction isolation levels](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html) | [32](../topics/32-databases-data-reliability/README.md) |
| [Packer documentation](https://developer.hashicorp.com/packer/docs) | [17](../topics/17-ansible-packer/README.md) |
| [Packer: Amazon EBS builder](https://developer.hashicorp.com/packer/integrations/hashicorp/amazon/latest/components/builder/ebs) | [17](../topics/17-ansible-packer/README.md) |
| [Packer: Docker builder](https://developer.hashicorp.com/packer/integrations/hashicorp/docker/latest/components/builder/docker) | [17](../topics/17-ansible-packer/README.md) |
| [Terraform CLI documentation](https://developer.hashicorp.com/terraform/cli) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [Terraform language documentation](https://developer.hashicorp.com/terraform/language) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [Terraform S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [Terraform: dependency lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [Terraform: import](https://developer.hashicorp.com/terraform/language/import) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [Terraform: refactoring with moved blocks](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [Terraform: tests](https://developer.hashicorp.com/terraform/language/tests) | [16](../topics/16-terraform-opentofu-iac/README.md), [39](../topics/39-testing-quality/README.md) |
| [HashiCorp Vault documentation](https://developer.hashicorp.com/vault/docs) | [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [Vault concepts](https://developer.hashicorp.com/vault/docs/concepts) | [22](../topics/22-iam-secrets/README.md) |
| [MDN: Cache-Control](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control) | [46](../topics/46-multiregion-edge/README.md) |
| [Diátaxis documentation framework](https://diataxis.fr/) | [45](../topics/45-developer-experience/README.md) |
| [EU Cyber Resilience Act](https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [Ansible documentation](https://docs.ansible.com/projects/ansible/latest/index.html) | [17](../topics/17-ansible-packer/README.md) |
| [Ansible: inventory guide](https://docs.ansible.com/projects/ansible/latest/inventory_guide/index.html) | [17](../topics/17-ansible-packer/README.md) |
| [Ansible: Windows guide](https://docs.ansible.com/projects/ansible/latest/os_guide/windows_usage.html) | [50](../topics/50-onprem-virtualization-windows/README.md) |
| [Ansible: playbook guide](https://docs.ansible.com/projects/ansible/latest/playbook_guide/index.html) | [17](../topics/17-ansible-packer/README.md) |
| [Ansible: check mode and diff mode](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html) | [17](../topics/17-ansible-packer/README.md) |
| [Ansible: using variables and precedence](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_variables.html) | [17](../topics/17-ansible-packer/README.md) |
| [Ansible: Vault guide](https://docs.ansible.com/projects/ansible/latest/vault_guide/index.html) | [17](../topics/17-ansible-packer/README.md) |
| [Molecule documentation](https://docs.ansible.com/projects/molecule/) | [39](../topics/39-testing-quality/README.md) |
| [Amazon EC2: instance metadata service](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) | [19](../topics/19-aws/README.md) |
| [Amazon SQS developer guide](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html) | [19](../topics/19-aws/README.md) |
| [CloudWatch Logs Insights query syntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html) | [19](../topics/19-aws/README.md) |
| [Amazon RDS Multi-AZ deployments](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html) | [19](../topics/19-aws/README.md) |
| [Amazon S3 user guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html) | [19](../topics/19-aws/README.md) |
| [Amazon S3: lifecycle management](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) | [47](../topics/47-storage-backup/README.md) |
| [Amazon S3: object lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html) | [47](../topics/47-storage-backup/README.md) |
| [AWS IAM security best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html) | [22](../topics/22-iam-secrets/README.md) |
| [IAM policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) | [19](../topics/19-aws/README.md) |
| [IAM Access Analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html) | [19](../topics/19-aws/README.md) |
| [DynamoDB best practices](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/best-practices.html) | [19](../topics/19-aws/README.md) |
| [AWS CLI user guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-welcome.html) | [19](../topics/19-aws/README.md) |
| [AWS Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html) | [18](../topics/18-cloud-architecture/README.md) |
| [AWS Elastic Load Balancing documentation](https://docs.aws.amazon.com/elasticloadbalancing/) | [55](../topics/55-load-balancers-proxies/README.md) |
| [Application Load Balancer troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) | [19](../topics/19-aws/README.md) |
| [AWS Fault Injection Service](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [AWS Lambda developer guide: best practices](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html) | [37](../topics/37-serverless-event-driven/README.md) |
| [AWS Lambda quotas](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html) | [37](../topics/37-serverless-event-driven/README.md) |
| [AWS Lambda: using Lambda with Amazon SQS](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html) | [37](../topics/37-serverless-event-driven/README.md) |
| [AWS Organizations: service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) | [18](../topics/18-cloud-architecture/README.md) |
| [AWS prescriptive guidance: saga pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga.html) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [AWS prescriptive guidance: transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [AWS Prescriptive Guidance: migration strategies](https://docs.aws.amazon.com/prescriptive-guidance/latest/large-migration-guide/migration-strategies.html) | [42](../topics/42-migration-modernization/README.md) |
| [AWS security incident response guide](https://docs.aws.amazon.com/security-ir/latest/userguide/security-incident-response-guide.html) | [57](../topics/57-security-operations-incident-response/README.md) |
| [IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html) | [19](../topics/19-aws/README.md) |
| [AWS Systems Manager Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) | [19](../topics/19-aws/README.md) |
| [AWS security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html) | [56](../topics/56-network-security-zero-trust/README.md) |
| [Amazon VPC user guide](https://docs.aws.amazon.com/vpc/latest/userguide/what-is-amazon-vpc.html) | [19](../topics/19-aws/README.md) |
| [AWS Shield](https://docs.aws.amazon.com/waf/latest/developerguide/shield-chapter.html) | [56](../topics/56-network-security-zero-trust/README.md) |
| [AWS Well-Architected Framework: cost optimization pillar](https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html) | [36](../topics/36-finops-sustainability/README.md) |
| [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) | [18](../topics/18-cloud-architecture/README.md), [35](../topics/35-system-design-architecture/README.md) |
| [AWS Well-Architected: performance efficiency](https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/welcome.html) | [31](../topics/31-performance-capacity/README.md) |
| [AWS: reducing the scope of impact with cell-based architecture](https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/reducing-scope-of-impact-with-cell-based-architecture.html) | [35](../topics/35-system-design-architecture/README.md) |
| [AWS Well-Architected reliability pillar](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html) | [19](../topics/19-aws/README.md) |
| [AWS whitepaper: multi-Region fundamentals](https://docs.aws.amazon.com/whitepapers/latest/aws-multi-region-fundamentals/aws-multi-region-fundamentals.html) | [46](../topics/46-multiregion-edge/README.md) |
| [Building a data perimeter on AWS](https://docs.aws.amazon.com/whitepapers/latest/building-a-data-perimeter-on-aws/building-a-data-perimeter-on-aws.html) | [19](../topics/19-aws/README.md) |
| [AWS: disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [Organizing your AWS environment using multiple accounts](https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html) | [18](../topics/18-cloud-architecture/README.md) |
| [Cilium documentation](https://docs.cilium.io/en/stable/) | [51](../topics/51-kubernetes-networking/README.md) |
| [Google Cloud Well-Architected Framework: cost optimization pillar](https://docs.cloud.google.com/architecture/framework/cost-optimization) | [36](../topics/36-finops-sustainability/README.md) |
| [Infrastructure reliability guide](https://docs.cloud.google.com/architecture/infra-reliability-guide) | [21](../topics/21-google-cloud/README.md), [46](../topics/46-multiregion-edge/README.md) |
| [Google Cloud: migrate to Google Cloud, get started](https://docs.cloud.google.com/architecture/migration-to-gcp-getting-started) | [42](../topics/42-migration-modernization/README.md) |
| [Google Cloud: MLOps continuous delivery and automation pipelines](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [Google Cloud Armor](https://docs.cloud.google.com/armor/docs/cloud-armor-overview) | [56](../topics/56-network-security-zero-trust/README.md) |
| [Google Cloud firewall policies](https://docs.cloud.google.com/firewall/docs/firewall-policies-overview) | [56](../topics/56-network-security-zero-trust/README.md) |
| [IAM overview](https://docs.cloud.google.com/iam/docs/overview) | [21](../topics/21-google-cloud/README.md) |
| [Workload Identity Federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation) | [21](../topics/21-google-cloud/README.md), [22](../topics/22-iam-secrets/README.md) |
| [GKE Autopilot overview](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/autopilot-overview) | [21](../topics/21-google-cloud/README.md) |
| [Cloud Load Balancing overview](https://docs.cloud.google.com/load-balancing/docs/load-balancing-overview) | [21](../topics/21-google-cloud/README.md), [55](../topics/55-load-balancers-proxies/README.md) |
| [Cloud Audit Logs](https://docs.cloud.google.com/logging/docs/audit) | [21](../topics/21-google-cloud/README.md) |
| [Pub/Sub exactly-once delivery](https://docs.cloud.google.com/pubsub/docs/exactly-once-delivery) | [21](../topics/21-google-cloud/README.md) |
| [Resource hierarchy](https://docs.cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy) | [21](../topics/21-google-cloud/README.md) |
| [Organization Policy Service](https://docs.cloud.google.com/resource-manager/docs/organization-policy/overview) | [21](../topics/21-google-cloud/README.md) |
| [Cloud Run: concurrency](https://docs.cloud.google.com/run/docs/about-concurrency) | [37](../topics/37-serverless-event-driven/README.md) |
| [What is Cloud Run](https://docs.cloud.google.com/run/docs/overview/what-is-cloud-run) | [21](../topics/21-google-cloud/README.md) |
| [gcloud CLI overview](https://docs.cloud.google.com/sdk/gcloud) | [21](../topics/21-google-cloud/README.md) |
| [Cloud SQL high availability](https://docs.cloud.google.com/sql/docs/postgres/high-availability) | [21](../topics/21-google-cloud/README.md) |
| [Cloud Storage soft delete](https://docs.cloud.google.com/storage/docs/soft-delete) | [21](../topics/21-google-cloud/README.md) |
| [VPC Service Controls](https://docs.cloud.google.com/vpc-service-controls/docs/overview) | [21](../topics/21-google-cloud/README.md) |
| [Shared VPC](https://docs.cloud.google.com/vpc/docs/shared-vpc) | [21](../topics/21-google-cloud/README.md) |
| [VPC networks](https://docs.cloud.google.com/vpc/docs/vpc) | [21](../topics/21-google-cloud/README.md) |
| [Crossplane documentation](https://docs.crossplane.io/) | [34](../topics/34-platform-engineering/README.md), [54](../topics/54-kubernetes-operators-crds/README.md) |
| [Docker build best practices](https://docs.docker.com/build/building/best-practices/) | [07](../topics/07-containers-docker/README.md) |
| [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/) | [07](../topics/07-containers-docker/README.md) |
| [Docker build secrets](https://docs.docker.com/build/building/secrets/) | [07](../topics/07-containers-docker/README.md) |
| [BuildKit](https://docs.docker.com/build/buildkit/) | [07](../topics/07-containers-docker/README.md) |
| [Docker Compose](https://docs.docker.com/compose/) | [07](../topics/07-containers-docker/README.md), [45](../topics/45-developer-experience/README.md) |
| [Docker Engine security](https://docs.docker.com/engine/security/) | [07](../topics/07-containers-docker/README.md) |
| [Docker rootless mode](https://docs.docker.com/engine/security/rootless/) | [07](../topics/07-containers-docker/README.md) |
| [Dockerfile reference](https://docs.docker.com/reference/dockerfile/) | [07](../topics/07-containers-docker/README.md) |
| [Feast feature store](https://docs.feast.dev/) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [Flagger documentation](https://docs.flagger.app/) | [14](../topics/14-release-engineering/README.md) |
| [Fluent Bit documentation](https://docs.fluentbit.io/manual/) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [dbt: data tests](https://docs.getdbt.com/docs/build/data-tests) | [49](../topics/49-dataops-pipelines/README.md) |
| [dbt: model contracts](https://docs.getdbt.com/docs/mesh/govern/model-contracts) | [49](../topics/49-dataops-pipelines/README.md) |
| [GitHub Actions: OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect) | [11](../topics/11-ci-cd-design/README.md), [12](../topics/12-github-actions/README.md), [22](../topics/22-iam-secrets/README.md) |
| [Workflow dependency lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles) | [12](../topics/12-github-actions/README.md) |
| [Managing environments for deployment](https://docs.github.com/en/actions/deployment/targeting-different-environments/using-environments-for-deployment) | [12](../topics/12-github-actions/README.md) |
| [Actions Runner Controller](https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners-with-actions-runner-controller/about-actions-runner-controller) | [12](../topics/12-github-actions/README.md) |
| [Contexts reference](https://docs.github.com/en/actions/learn-github-actions/contexts) | [12](../topics/12-github-actions/README.md) |
| [GitHub Actions Importer](https://docs.github.com/en/actions/migrating-to-github-actions/automated-migrations/automating-migration-with-github-actions-importer) | [13](../topics/13-gitlab-jenkins/README.md) |
| [GitHub Actions: secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) | [11](../topics/11-ci-cd-design/README.md), [12](../topics/12-github-actions/README.md) |
| [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) | [12](../topics/12-github-actions/README.md) |
| [Artifact attestations](https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds) | [12](../topics/12-github-actions/README.md) |
| [Events that trigger workflows](https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows) | [12](../topics/12-github-actions/README.md) |
| [Reusing workflows](https://docs.github.com/en/actions/using-workflows/reusing-workflows) | [12](../topics/12-github-actions/README.md) |
| [GitHub Dependabot options reference](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [Dependabot version updates for actions](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot) | [12](../topics/12-github-actions/README.md) |
| [GitHub: about protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) | [04](../topics/04-git-collaboration/README.md) |
| [GitHub: about rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets) | [04](../topics/04-git-collaboration/README.md) |
| [GitHub: about code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) | [04](../topics/04-git-collaboration/README.md) |
| [GitLab: CI/CD components](https://docs.gitlab.com/ci/components/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [GitLab: pipeline architecture](https://docs.gitlab.com/ci/pipelines/pipeline_architectures/) | [11](../topics/11-ci-cd-design/README.md) |
| [GitLab: OpenID Connect ID tokens](https://docs.gitlab.com/ci/secrets/id_token_authentication/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [GitLab CI/CD YAML reference](https://docs.gitlab.com/ci/yaml/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [GitLab: workflow rules](https://docs.gitlab.com/ci/yaml/workflow/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [GitLab Runner executors](https://docs.gitlab.com/runner/executors/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [GitLab Runner security](https://docs.gitlab.com/runner/security/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [GitLab: protected branches](https://docs.gitlab.com/user/project/repository/branches/protected/) | [04](../topics/04-git-collaboration/README.md) |
| [Gradle: dependency locking](https://docs.gradle.org/current/userguide/dependency_locking.html) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [HAProxy documentation](https://docs.haproxy.org/) | [55](../topics/55-load-balancers-proxies/README.md) |
| [Kargo documentation](https://docs.kargo.io/) | [15](../topics/15-gitops/README.md) |
| [Linux kernel documentation: pressure stall information](https://docs.kernel.org/accounting/psi.html) | [02](../topics/02-linux-operating-systems/README.md), [44](../topics/44-troubleshooting-method/README.md), [59](../topics/59-linux-performance-tuning/README.md) |
| [Linux kernel documentation: cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) | [02](../topics/02-linux-operating-systems/README.md), [59](../topics/59-linux-performance-tuning/README.md) |
| [Linux kernel documentation: sysctl](https://docs.kernel.org/admin-guide/sysctl/index.html) | [02](../topics/02-linux-operating-systems/README.md), [59](../topics/59-linux-performance-tuning/README.md) |
| [Linux kernel BPF documentation](https://docs.kernel.org/bpf/) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [Linux kernel: KVM documentation](https://docs.kernel.org/virt/kvm/index.html) | [50](../topics/50-onprem-virtualization-windows/README.md) |
| [LitmusChaos documentation](https://docs.litmuschaos.io/) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [NGINX: HTTP load balancing](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/) | [55](../topics/55-load-balancers-proxies/README.md) |
| [NGINX: reverse proxy](https://docs.nginx.com/nginx/admin-guide/web-server/reverse-proxy/) | [55](../topics/55-load-balancers-proxies/README.md) |
| [npm ci](https://docs.npmjs.com/cli/commands/npm-ci) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [NVIDIA GPU Operator](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [Pact contract testing](https://docs.pact.io/) | [39](../topics/39-testing-quality/README.md) |
| [Podman documentation](https://docs.podman.io/) | [07](../topics/07-containers-docker/README.md) |
| [Powertools for AWS Lambda (Python): idempotency](https://docs.powertools.aws.dev/lambda/python/latest/utilities/idempotency/) | [37](../topics/37-serverless-event-driven/README.md) |
| [Python logging HOWTO](https://docs.python.org/3/howto/logging.html) | [05](../topics/05-scripting-automation/README.md) |
| [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html) | [05](../topics/05-scripting-automation/README.md) |
| [Python unittest](https://docs.python.org/3/library/unittest.html) | [39](../topics/39-testing-quality/README.md) |
| [Red Hat: Using SELinux](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/using_selinux/index) | [02](../topics/02-linux-operating-systems/README.md) |
| [Renovate documentation](https://docs.renovatebot.com/) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [Sigstore: verifying signatures with cosign](https://docs.sigstore.dev/cosign/verifying/verify/) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [Temporal documentation](https://docs.temporal.io/) | [37](../topics/37-serverless-event-driven/README.md) |
| [Calico documentation](https://docs.tigera.io/calico/latest/about/) | [51](../topics/51-kubernetes-networking/README.md) |
| [Tilt documentation](https://docs.tilt.dev/) | [45](../topics/45-developer-experience/README.md) |
| [vLLM documentation: production metrics](https://docs.vllm.ai/en/latest/usage/metrics/) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [DORA AI research](https://dora.dev/ai/) | [41](../topics/41-ai-assisted-operations/README.md) |
| [DORA capability catalog](https://dora.dev/capabilities/) | [01](../topics/01-devops-culture/README.md), [43](../topics/43-principal-engineering/README.md) |
| [DORA: continuous delivery](https://dora.dev/capabilities/continuous-delivery/) | [11](../topics/11-ci-cd-design/README.md) |
| [DORA: continuous integration](https://dora.dev/capabilities/continuous-integration/) | [11](../topics/11-ci-cd-design/README.md) |
| [DORA: documentation quality](https://dora.dev/capabilities/documentation-quality/) | [45](../topics/45-developer-experience/README.md) |
| [DORA: generative organizational culture](https://dora.dev/capabilities/generative-organizational-culture/) | [01](../topics/01-devops-culture/README.md) |
| [DORA: platform engineering capability](https://dora.dev/capabilities/platform-engineering/) | [34](../topics/34-platform-engineering/README.md) |
| [DORA research: streamlining change approval](https://dora.dev/capabilities/streamlining-change-approval/) | [58](../topics/58-compliance-audit-evidence/README.md) |
| [DORA: 2025 State of AI-assisted Software Development](https://dora.dev/dora-report-2025/) | [41](../topics/41-ai-assisted-operations/README.md) |
| [DORA: software delivery performance metrics](https://dora.dev/guides/dora-metrics/) | [01](../topics/01-devops-culture/README.md) |
| [Spotify: how we use golden paths](https://engineering.atspotify.com/2020/08/how-we-use-golden-paths-to-solve-fragmentation-in-our-software-ecosystem/) | [34](../topics/34-platform-engineering/README.md) |
| [etcd: disaster recovery](https://etcd.io/docs/latest/op-guide/recovery/) | [47](../topics/47-storage-backup/README.md) |
| [EU NIS2 Directive](https://eur-lex.europa.eu/eli/dir/2022/2555/oj) | [58](../topics/58-compliance-audit-evidence/README.md) |
| [EU GDPR text](https://eur-lex.europa.eu/eli/reg/2016/679/oj) | [58](../topics/58-compliance-audit-evidence/README.md) |
| [EU Digital Operational Resilience Act (DORA)](https://eur-lex.europa.eu/eli/reg/2022/2554/oj) | [58](../topics/58-compliance-audit-evidence/README.md) |
| [EU Cyber Resilience Act](https://eur-lex.europa.eu/eli/reg/2024/2847/oj) | [58](../topics/58-compliance-audit-evidence/README.md) |
| [External Secrets Operator](https://external-secrets.io/latest/) | [15](../topics/15-gitops/README.md), [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [Falco documentation](https://falco.org/docs/) | [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [fio documentation](https://fio.readthedocs.io/en/latest/) | [47](../topics/47-storage-backup/README.md) |
| [Flux: Kustomization API](https://fluxcd.io/flux/components/kustomize/kustomizations/) | [15](../topics/15-gitops/README.md) |
| [Flux concepts](https://fluxcd.io/flux/concepts/) | [15](../topics/15-gitops/README.md) |
| [Flux: image update automation](https://fluxcd.io/flux/guides/image-update/) | [15](../topics/15-gitops/README.md) |
| [Flux: managing secrets with SOPS](https://fluxcd.io/flux/guides/mozilla-sops/) | [15](../topics/15-gitops/README.md) |
| [FOCUS specification](https://focus.finops.org/focus-specification/) | [36](../topics/36-finops-sustainability/README.md) |
| [Gateway API documentation](https://gateway-api.sigs.k8s.io/) | [38](../topics/38-gateway-service-mesh/README.md) |
| [Gateway API: BackendTLSPolicy](https://gateway-api.sigs.k8s.io/api-types/backendtlspolicy/) | [38](../topics/38-gateway-service-mesh/README.md) |
| [Envoy Gateway documentation](https://gateway.envoyproxy.io/docs/) | [38](../topics/38-gateway-service-mesh/README.md) |
| [OWASP GenAI Security Project](https://genai.owasp.org/) | [41](../topics/41-ai-assisted-operations/README.md) |
| [OWASP Top 10 for LLM applications](https://genai.owasp.org/llm-top-10/) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [SOPS](https://getsops.io/docs/) | [15](../topics/15-gitops/README.md) |
| [Latency numbers every programmer should know](https://gist.github.com/jboner/2841832) | [35](../topics/35-system-design-architecture/README.md) |
| [Git LFS](https://git-lfs.com/) | [04](../topics/04-git-collaboration/README.md) |
| [Pro Git book](https://git-scm.com/book/en/v2) | [04](../topics/04-git-collaboration/README.md) |
| [Pro Git: Git internals](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain) | [04](../topics/04-git-collaboration/README.md) |
| [Git reference documentation](https://git-scm.com/docs) | [04](../topics/04-git-collaboration/README.md) |
| [Git: git-bisect documentation](https://git-scm.com/docs/git-bisect) | [44](../topics/44-troubleshooting-method/README.md) |
| [OpenSLO specification](https://github.com/OpenSLO/OpenSLO) | [28](../topics/28-sre-slos-error-budgets/README.md) |
| [ansible-lint](https://github.com/ansible/ansible-lint) | [17](../topics/17-ansible-packer/README.md) |
| [AWX](https://github.com/ansible/awx) | [17](../topics/17-ansible-packer/README.md) |
| [Molecule](https://github.com/ansible/molecule) | [17](../topics/17-ansible-packer/README.md) |
| [CIS Kubernetes Benchmark (kube-bench)](https://github.com/aquasecurity/kube-bench) | [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [bats-core testing framework](https://github.com/bats-core/bats-core) | [05](../topics/05-scripting-automation/README.md) |
| [py-spy](https://github.com/benfred/py-spy) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets) | [15](../topics/15-gitops/README.md) |
| [bpftrace](https://github.com/bpftrace/bpftrace) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [wrk2 and coordinated omission](https://github.com/giltene/wrk2) | [31](../topics/31-performance-capacity/README.md) |
| [gh-ost online schema migration](https://github.com/github/gh-ost) | [14](../topics/14-release-engineering/README.md) |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | [04](../topics/04-git-collaboration/README.md) |
| [helm-unittest](https://github.com/helm-unittest/helm-unittest) | [10](../topics/10-helm-kustomize/README.md) |
| [chart-testing](https://github.com/helm/chart-testing) | [10](../topics/10-helm-kustomize/README.md) |
| [BCC tools](https://github.com/iovisor/bcc) | [27](../topics/27-logging-tracing-profiling/README.md), [59](../topics/59-linux-performance-tuning/README.md) |
| [ingress2gateway](https://github.com/kubernetes-sigs/ingress2gateway) | [38](../topics/38-gateway-service-mesh/README.md) |
| [Cluster Autoscaler FAQ](https://github.com/kubernetes/autoscaler/blob/master/cluster-autoscaler/FAQ.md) | [53](../topics/53-autoscaling/README.md) |
| [Vertical Pod Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler) | [53](../topics/53-autoscaling/README.md) |
| [git-filter-repo](https://github.com/newren/git-filter-repo) | [04](../topics/04-git-collaboration/README.md) |
| [OpenTelemetry Collector filelog receiver](https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/receiver/filelogreceiver) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [OCI image specification](https://github.com/opencontainers/image-spec) | [07](../topics/07-containers-docker/README.md) |
| [OCI runtime specification](https://github.com/opencontainers/runtime-spec) | [07](../topics/07-containers-docker/README.md) |
| [Pyrra](https://github.com/pyrra-dev/pyrra) | [28](../topics/28-sre-slos-error-budgets/README.md) |
| [Atomic Red Team](https://github.com/redcanaryco/atomic-red-team) | [57](../topics/57-security-operations-incident-response/README.md) |
| [TFLint](https://github.com/terraform-linters/tflint) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [kubeconform](https://github.com/yannh/kubeconform) | [10](../topics/10-helm-kustomize/README.md), [39](../topics/39-testing-quality/README.md) |
| [Go diagnostics and pprof](https://go.dev/doc/diagnostics) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [Effective Go](https://go.dev/doc/effective_go) | [05](../topics/05-scripting-automation/README.md) |
| [Go modules reference](https://go.dev/ref/mod) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [Google Shell Style Guide](https://google.github.io/styleguide/shellguide.html) | [05](../topics/05-scripting-automation/README.md) |
| [Grafana documentation](https://grafana.com/docs/grafana/latest/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Grafana provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/) | [26](../topics/26-prometheus-grafana/README.md) |
| [k6 documentation](https://grafana.com/docs/k6/latest/) | [31](../topics/31-performance-capacity/README.md), [39](../topics/39-testing-quality/README.md) |
| [k6: open and closed models](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/open-vs-closed/) | [31](../topics/31-performance-capacity/README.md) |
| [Grafana Loki: LogQL](https://grafana.com/docs/loki/latest/query/) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [Grafana Tempo: TraceQL](https://grafana.com/docs/tempo/latest/traceql/) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [gRPC health checking](https://grpc.io/docs/guides/health-checking/) | [48](../topics/48-http-api-reliability/README.md) |
| [gRPC core concepts](https://grpc.io/docs/what-is-grpc/core-concepts/) | [48](../topics/48-http-api-reliability/README.md) |
| [gVisor documentation](https://gvisor.dev/docs/) | [07](../topics/07-containers-docker/README.md) |
| [Helm documentation](https://helm.sh/docs/) | [10](../topics/10-helm-kustomize/README.md) |
| [Chart best practices](https://helm.sh/docs/chart_best_practices/) | [10](../topics/10-helm-kustomize/README.md) |
| [Chart template guide](https://helm.sh/docs/chart_template_guide/) | [10](../topics/10-helm-kustomize/README.md) |
| [Helm values files](https://helm.sh/docs/chart_template_guide/values_files/) | [10](../topics/10-helm-kustomize/README.md) |
| [Helm 4 overview](https://helm.sh/docs/overview/) | [10](../topics/10-helm-kustomize/README.md) |
| [Helm chart hooks](https://helm.sh/docs/topics/charts_hooks/) | [10](../topics/10-helm-kustomize/README.md) |
| [Using OCI-based registries with Helm](https://helm.sh/docs/topics/registries/) | [10](../topics/10-helm-kustomize/README.md) |
| [Hugging Face: safetensors](https://huggingface.co/docs/safetensors/) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [Hypothesis documentation](https://hypothesis.readthedocs.io/) | [39](../topics/39-testing-quality/README.md) |
| [Apache Iceberg documentation](https://iceberg.apache.org/docs/latest/) | [49](../topics/49-dataops-pipelines/README.md) |
| [in-toto](https://in-toto.io/) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [Istio documentation](https://istio.io/latest/docs/) | [38](../topics/38-gateway-service-mesh/README.md) |
| [Istio ambient mode overview](https://istio.io/latest/docs/ambient/overview/) | [38](../topics/38-gateway-service-mesh/README.md) |
| [Jepsen analyses of distributed databases](https://jepsen.io/analyses) | [32](../topics/32-databases-data-reliability/README.md) |
| [Jepsen: consistency models](https://jepsen.io/consistency) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [jq manual](https://jqlang.github.io/jq/manual/) | [05](../topics/05-scripting-automation/README.md) |
| [Apache Kafka Docker quickstart](https://kafka.apache.org/43/getting-started/docker/) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [Apache Kafka documentation](https://kafka.apache.org/documentation/) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [Karpenter documentation](https://karpenter.sh/docs/) | [53](../topics/53-autoscaling/README.md) |
| [KEDA documentation](https://keda.sh/docs/) | [37](../topics/37-serverless-event-driven/README.md), [53](../topics/53-autoscaling/README.md) |
| [keepalived documentation](https://keepalived.readthedocs.io/) | [55](../topics/55-load-balancers-proxies/README.md) |
| [kind quick start](https://kind.sigs.k8s.io/docs/user/quick-start/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Knative documentation](https://knative.dev/docs/) | [37](../topics/37-serverless-event-driven/README.md) |
| [kopf documentation](https://kopf.readthedocs.io/) | [54](../topics/54-kubernetes-operators-crds/README.md) |
| [kro documentation](https://kro.run/docs/overview) | [54](../topics/54-kubernetes-operators-crds/README.md) |
| [KServe documentation](https://kserve.github.io/website/) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [Kustomize reference](https://kubectl.docs.kubernetes.io/references/kustomize/) | [10](../topics/10-helm-kustomize/README.md) |
| [Kubernetes blog: nftables mode for kube-proxy](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/) | [51](../topics/51-kubernetes-networking/README.md) |
| [Kubernetes blog: Gateway API 1.4](https://kubernetes.io/blog/2025/11/06/gateway-api-v1-4/) | [38](../topics/38-gateway-service-mesh/README.md) |
| [Kubernetes blog: Ingress NGINX retirement](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) | [38](../topics/38-gateway-service-mesh/README.md) |
| [Kubernetes blog: in-place pod resize graduates to stable](https://kubernetes.io/blog/2025/12/19/kubernetes-v1-35-in-place-pod-resize-ga/) | [53](../topics/53-autoscaling/README.md) |
| [API Priority and Fairness](https://kubernetes.io/docs/concepts/cluster-administration/flow-control/) | [09](../topics/09-kubernetes-production/README.md) |
| [Kubernetes: cluster networking](https://kubernetes.io/docs/concepts/cluster-administration/networking/) | [51](../topics/51-kubernetes-networking/README.md) |
| [Kubernetes: node autoscaling](https://kubernetes.io/docs/concepts/cluster-administration/node-autoscaling/) | [53](../topics/53-autoscaling/README.md) |
| [ConfigMaps](https://kubernetes.io/docs/concepts/configuration/configmap/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Liveness, readiness, and startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Resource management for pods and containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) | [08](../topics/08-kubernetes-fundamentals/README.md), [31](../topics/31-performance-capacity/README.md) |
| [Kubernetes Secrets](https://kubernetes.io/docs/concepts/configuration/secret/) | [22](../topics/22-iam-secrets/README.md) |
| [Kubernetes: custom resources](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) | [54](../topics/54-kubernetes-operators-crds/README.md) |
| [Kubernetes: operator pattern](https://kubernetes.io/docs/concepts/extend-kubernetes/operator/) | [54](../topics/54-kubernetes-operators-crds/README.md) |
| [Kubernetes components](https://kubernetes.io/docs/concepts/overview/components/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Kubernetes objects](https://kubernetes.io/docs/concepts/overview/working-with-objects/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Kubernetes: finalizers](https://kubernetes.io/docs/concepts/overview/working-with-objects/finalizers/) | [54](../topics/54-kubernetes-operators-crds/README.md) |
| [Assigning pods to nodes](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Kubernetes: Dynamic Resource Allocation](https://kubernetes.io/docs/concepts/scheduling-eviction/dynamic-resource-allocation/) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [Node-pressure eviction](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/) | [09](../topics/09-kubernetes-production/README.md) |
| [Taints and tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Pod topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Kubernetes: security overview](https://kubernetes.io/docs/concepts/security/) | [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [Kubernetes: multi-tenancy](https://kubernetes.io/docs/concepts/security/multi-tenancy/) | [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) | [09](../topics/09-kubernetes-production/README.md), [24](../topics/24-policy-security-governance/README.md), [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/) | [24](../topics/24-policy-security-governance/README.md), [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [Kubernetes: RBAC good practices](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) | [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [Kubernetes: good practices for Secrets](https://kubernetes.io/docs/concepts/security/secrets-good-practices/) | [22](../topics/22-iam-secrets/README.md) |
| [Kubernetes: DNS for Services and Pods](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) | [51](../topics/51-kubernetes-networking/README.md) |
| [Kubernetes: Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) | [51](../topics/51-kubernetes-networking/README.md) |
| [Services](https://kubernetes.io/docs/concepts/services-networking/service/) | [08](../topics/08-kubernetes-fundamentals/README.md), [51](../topics/51-kubernetes-networking/README.md) |
| [Kubernetes: persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) | [47](../topics/47-storage-backup/README.md) |
| [Kubernetes: storage classes](https://kubernetes.io/docs/concepts/storage/storage-classes/) | [47](../topics/47-storage-backup/README.md) |
| [Kubernetes: volume snapshots](https://kubernetes.io/docs/concepts/storage/volume-snapshots/) | [47](../topics/47-storage-backup/README.md) |
| [Kubernetes: autoscaling workloads](https://kubernetes.io/docs/concepts/workloads/autoscaling/) | [53](../topics/53-autoscaling/README.md) |
| [Kubernetes: Horizontal Pod Autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) | [53](../topics/53-autoscaling/README.md) |
| [Workload resources](https://kubernetes.io/docs/concepts/workloads/controllers/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Disruptions and PodDisruptionBudgets](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/) | [09](../topics/09-kubernetes-production/README.md) |
| [Pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Sidecar containers](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Kubernetes admission controllers](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/) | [24](../topics/24-policy-security-governance/README.md) |
| [Kubernetes: dynamic admission control](https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/) | [54](../topics/54-kubernetes-operators-crds/README.md) |
| [Kubernetes RBAC authorization](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) | [22](../topics/22-iam-secrets/README.md) |
| [Kubernetes ValidatingAdmissionPolicy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) | [24](../topics/24-policy-security-governance/README.md), [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [kubectl quick reference](https://kubernetes.io/docs/reference/kubectl/quick-reference/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Kubernetes: virtual IPs and service proxies](https://kubernetes.io/docs/reference/networking/virtual-ips/) | [51](../topics/51-kubernetes-networking/README.md) |
| [Kubernetes API concepts](https://kubernetes.io/docs/reference/using-api/api-concepts/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Deprecated API migration guide](https://kubernetes.io/docs/reference/using-api/deprecation-guide/) | [09](../topics/09-kubernetes-production/README.md) |
| [Server-side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/) | [10](../topics/10-helm-kustomize/README.md) |
| [Considerations for large clusters](https://kubernetes.io/docs/setup/best-practices/cluster-large/) | [09](../topics/09-kubernetes-production/README.md) |
| [Kubernetes: container runtimes](https://kubernetes.io/docs/setup/production-environment/container-runtimes/) | [07](../topics/07-containers-docker/README.md) |
| [Operating etcd clusters for Kubernetes](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/) | [09](../topics/09-kubernetes-production/README.md) |
| [Kubernetes: CPU management policies](https://kubernetes.io/docs/tasks/administer-cluster/cpu-management-policies/) | [59](../topics/59-linux-performance-tuning/README.md) |
| [Kubernetes: encrypting confidential data at rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/) | [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [Using NodeLocal DNSCache](https://kubernetes.io/docs/tasks/administer-cluster/nodelocaldns/) | [09](../topics/09-kubernetes-production/README.md), [51](../topics/51-kubernetes-networking/README.md) |
| [Reserve compute resources for system daemons](https://kubernetes.io/docs/tasks/administer-cluster/reserve-compute-resources/) | [09](../topics/09-kubernetes-production/README.md) |
| [Safely drain a node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/) | [09](../topics/09-kubernetes-production/README.md) |
| [Kubernetes: using sysctls in a cluster](https://kubernetes.io/docs/tasks/administer-cluster/sysctl-cluster/) | [59](../topics/59-linux-performance-tuning/README.md) |
| [Kubernetes: troubleshooting applications](https://kubernetes.io/docs/tasks/debug/debug-application/) | [44](../topics/44-troubleshooting-method/README.md) |
| [Debug pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/) | [08](../topics/08-kubernetes-fundamentals/README.md) |
| [Kubernetes: debug running pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/) | [44](../topics/44-troubleshooting-method/README.md) |
| [Auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) | [09](../topics/09-kubernetes-production/README.md), [52](../topics/52-kubernetes-security-multitenancy/README.md) |
| [crictl user guide](https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/) | [07](../topics/07-containers-docker/README.md) |
| [Kubernetes: extend the API with CustomResourceDefinitions](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/) | [54](../topics/54-kubernetes-operators-crds/README.md) |
| [Kustomize with kubectl](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/) | [10](../topics/10-helm-kustomize/README.md) |
| [Specifying a disruption budget](https://kubernetes.io/docs/tasks/run-application/configure-pdb/) | [09](../topics/09-kubernetes-production/README.md) |
| [Version skew policy](https://kubernetes.io/releases/version-skew-policy/) | [09](../topics/09-kubernetes-production/README.md) |
| [KubeVirt user guide](https://kubevirt.io/user-guide/) | [50](../topics/50-onprem-virtualization-windows/README.md) |
| [Kueue documentation](https://kueue.sigs.k8s.io/docs/) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [Kyverno documentation](https://kyverno.io/docs/) | [23](../topics/23-devsecops-supply-chain/README.md), [24](../topics/24-policy-security-governance/README.md) |
| [Green Software Foundation: carbon-aware software](https://learn.greensoftware.foundation/carbon-awareness/) | [36](../topics/36-finops-sustainability/README.md) |
| [AKS best practices](https://learn.microsoft.com/en-us/azure/aks/best-practices) | [20](../topics/20-azure/README.md) |
| [Azure load balancing options](https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/load-balancing-overview) | [55](../topics/55-load-balancers-proxies/README.md) |
| [Azure architecture center: cloud design patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/) | [35](../topics/35-system-design-architecture/README.md) |
| [Azure Architecture Center: deployment stamps pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/deployment-stamp) | [46](../topics/46-multiregion-edge/README.md) |
| [Azure Architecture Center: strangler fig pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig) | [42](../topics/42-migration-modernization/README.md) |
| [Azure Functions reliable event processing](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reliable-event-processing) | [37](../topics/37-serverless-event-driven/README.md) |
| [Azure Functions hosting options](https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale) | [37](../topics/37-serverless-event-driven/README.md) |
| [Log queries in Azure Monitor (KQL)](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-query-overview) | [20](../topics/20-azure/README.md) |
| [Bicep documentation](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview) | [20](../topics/20-azure/README.md) |
| [Azure Resource Manager overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview) | [20](../topics/20-azure/README.md) |
| [Azure Chaos Studio](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [Microsoft Cloud Adoption Framework: migrate](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/migrate/) | [42](../topics/42-migration-modernization/README.md) |
| [Azure landing zones (Cloud Adoption Framework)](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/) | [18](../topics/18-cloud-architecture/README.md), [20](../topics/20-azure/README.md) |
| [Azure Container Apps overview](https://learn.microsoft.com/en-us/azure/container-apps/overview) | [20](../topics/20-azure/README.md) |
| [Azure Policy overview](https://learn.microsoft.com/en-us/azure/governance/policy/overview) | [20](../topics/20-azure/README.md) |
| [Azure Resource Graph](https://learn.microsoft.com/en-us/azure/governance/resource-graph/overview) | [20](../topics/20-azure/README.md) |
| [Key Vault: Azure RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide) | [20](../topics/20-azure/README.md) |
| [Private endpoint DNS configuration](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns) | [20](../topics/20-azure/README.md) |
| [Azure RBAC overview](https://learn.microsoft.com/en-us/azure/role-based-access-control/overview) | [20](../topics/20-azure/README.md) |
| [Azure: shared responsibility in the cloud](https://learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility) | [18](../topics/18-cloud-architecture/README.md) |
| [Azure Storage redundancy](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy) | [20](../topics/20-azure/README.md) |
| [Network security groups](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview) | [20](../topics/20-azure/README.md), [56](../topics/56-network-security-zero-trust/README.md) |
| [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) | [18](../topics/18-cloud-architecture/README.md), [20](../topics/20-azure/README.md) |
| [Azure Well-Architected Framework: reliability](https://learn.microsoft.com/en-us/azure/well-architected/reliability/) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [Azure CLI documentation](https://learn.microsoft.com/en-us/cli/azure/) | [20](../topics/20-azure/README.md) |
| [Microsoft: FinOps Framework overview](https://learn.microsoft.com/en-us/cloud-computing/finops/framework/finops-framework) | [36](../topics/36-finops-sustainability/README.md) |
| [Managed identities for Azure resources](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview) | [20](../topics/20-azure/README.md) |
| [Workload identity federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation) | [20](../topics/20-azure/README.md) |
| [PowerShell documentation](https://learn.microsoft.com/en-us/powershell/) | [50](../topics/50-onprem-virtualization-windows/README.md) |
| [Microsoft: Just Enough Administration](https://learn.microsoft.com/en-us/powershell/scripting/security/remoting/jea/overview) | [50](../topics/50-onprem-virtualization-windows/README.md) |
| [Microsoft: Active Directory forest recovery guide](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-guide) | [50](../topics/50-onprem-virtualization-windows/README.md) |
| [Microsoft: Hyper-V overview](https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/overview) | [50](../topics/50-onprem-virtualization-windows/README.md) |
| [Will Larson: writing an engineering strategy](https://lethain.com/eng-strategies/) | [43](../topics/43-principal-engineering/README.md) |
| [Let's Encrypt: certificate lifetime rationale and plans](https://letsencrypt.org/docs/cert-lifetimes/) | [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [Linkerd documentation](https://linkerd.io/docs/) | [38](../topics/38-gateway-service-mesh/README.md) |
| [proc(5) manual page](https://man7.org/linux/man-pages/man5/proc.5.html) | [02](../topics/02-linux-operating-systems/README.md) |
| [capabilities(7) manual page](https://man7.org/linux/man-pages/man7/capabilities.7.html) | [02](../topics/02-linux-operating-systems/README.md) |
| [namespaces(7) manual page](https://man7.org/linux/man-pages/man7/namespaces.7.html) | [02](../topics/02-linux-operating-systems/README.md) |
| [Martin Kleppmann: How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [Martin Fowler: Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html) | [01](../topics/01-devops-culture/README.md), [11](../topics/11-ci-cd-design/README.md) |
| [Martin Fowler: feature toggles](https://martinfowler.com/articles/feature-toggles.html) | [14](../topics/14-release-engineering/README.md) |
| [Martin Fowler: the practical test pyramid](https://martinfowler.com/articles/practical-test-pyramid.html) | [39](../topics/39-testing-quality/README.md) |
| [Martin Fowler: what I talk about when I talk about platforms](https://martinfowler.com/articles/talk-about-platforms.html) | [34](../topics/34-platform-engineering/README.md) |
| [Martin Fowler: branch by abstraction](https://martinfowler.com/bliki/BranchByAbstraction.html) | [42](../topics/42-migration-modernization/README.md) |
| [Martin Fowler: monolith first](https://martinfowler.com/bliki/MonolithFirst.html) | [35](../topics/35-system-design-architecture/README.md) |
| [Maven: introduction to the dependency mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [mise documentation](https://mise.jdx.dev/) | [45](../topics/45-developer-experience/README.md) |
| [MLflow documentation](https://mlflow.org/docs/latest/) | [40](../topics/40-mlops-llmops-gpu/README.md) |
| [Model Context Protocol specification](https://modelcontextprotocol.io/) | [41](../topics/41-ai-assisted-operations/README.md) |
| [Linux performance analysis in 60,000 milliseconds (Netflix Technology Blog)](https://netflixtechblog.com/linux-performance-analysis-in-60-000-milliseconds-accc10403c55) | [02](../topics/02-linux-operating-systems/README.md) |
| [Network Policy API (SIG Network)](https://network-policy-api.sigs.k8s.io/) | [51](../topics/51-kubernetes-networking/README.md) |
| [Apache Flink: timely stream processing](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/) | [49](../topics/49-dataops-pipelines/README.md) |
| [Gatekeeper documentation](https://open-policy-agent.github.io/gatekeeper/website/docs/) | [24](../topics/24-policy-security-governance/README.md) |
| [OpenBao documentation](https://openbao.org/docs/) | [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [OpenCost](https://opencost.io/docs/) | [36](../topics/36-finops-sustainability/README.md) |
| [OpenFeature specification](https://openfeature.dev/specification/) | [14](../topics/14-release-engineering/README.md) |
| [OpenGitOps principles](https://opengitops.dev/) | [15](../topics/15-gitops/README.md) |
| [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) | [22](../topics/22-iam-secrets/README.md) |
| [OpenLineage documentation](https://openlineage.io/docs/) | [49](../topics/49-dataops-pipelines/README.md) |
| [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [Collector deployment patterns](https://opentelemetry.io/docs/collector/deployment/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [Collector resiliency](https://opentelemetry.io/docs/collector/resiliency/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [OpenTelemetry concepts](https://opentelemetry.io/docs/concepts/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [Sampling concepts](https://opentelemetry.io/docs/concepts/sampling/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [OpenTelemetry logs](https://opentelemetry.io/docs/concepts/signals/logs/) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [OpenTelemetry Operator for Kubernetes](https://opentelemetry.io/docs/platforms/kubernetes/operator/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [SDK environment variables](https://opentelemetry.io/docs/specs/otel/configuration/sdk-environment-variables/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [OpenTelemetry semantic conventions](https://opentelemetry.io/docs/specs/semconv/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [OpenTelemetry specification status](https://opentelemetry.io/docs/specs/status/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [OpenTofu documentation](https://opentofu.org/docs/) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [OpenTofu: testing](https://opentofu.org/docs/cli/commands/test/) | [39](../topics/39-testing-quality/README.md) |
| [OpenTofu: migration guide](https://opentofu.org/docs/intro/migration/) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [OpenTofu: what's new](https://opentofu.org/docs/intro/whats-new/) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [OpenTofu: ephemeral resources](https://opentofu.org/docs/language/ephemerality/ephemeral-resources/) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [OpenTofu: state and plan encryption](https://opentofu.org/docs/language/state/encryption/) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [OpenVEX](https://openvex.dev/) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [OWASP API Security Top 10](https://owasp.org/API-Security/) | [48](../topics/48-http-api-reliability/README.md) |
| [OWASP threat modeling](https://owasp.org/www-community/Threat_Modeling) | [24](../topics/24-policy-security-governance/README.md) |
| [OWASP DevSecOps Guideline](https://owasp.org/www-project-devsecops-guideline/) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [OWASP Top 10 CI/CD Security Risks](https://owasp.org/www-project-top-10-ci-cd-security-risks/) | [11](../topics/11-ci-cd-design/README.md) |
| [OWASP Top 10](https://owasp.org/www-project-top-ten/) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [OWASP SAMM](https://owaspsamm.org/) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [Python packaging user guide](https://packaging.python.org/en/latest/) | [05](../topics/05-scripting-automation/README.md), [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [Patroni](https://patroni.readthedocs.io/) | [32](../topics/32-databases-data-reliability/README.md) |
| [perf wiki](https://perfwiki.github.io/main/) | [59](../topics/59-linux-performance-tuning/README.md) |
| [pip secure installs (hash-checking mode)](https://pip.pypa.io/en/stable/topics/secure-installs/) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [Go context package](https://pkg.go.dev/context) | [05](../topics/05-scripting-automation/README.md) |
| [pre-commit framework](https://pre-commit.com/) | [04](../topics/04-git-collaboration/README.md), [45](../topics/45-developer-experience/README.md) |
| [Principles of Chaos Engineering](https://principlesofchaos.org/) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [Prometheus Operator](https://prometheus-operator.dev/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Alertmanager configuration](https://prometheus.io/docs/alerting/latest/configuration/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Prometheus overview](https://prometheus.io/docs/introduction/overview/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Prometheus histograms and summaries](https://prometheus.io/docs/practices/histograms/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Prometheus instrumentation practices](https://prometheus.io/docs/practices/instrumentation/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Prometheus metric and label naming](https://prometheus.io/docs/practices/naming/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Recording rules](https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Unit testing rules with promtool](https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/) | [26](../topics/26-prometheus-grafana/README.md) |
| [PromQL basics](https://prometheus.io/docs/prometheus/latest/querying/basics/) | [26](../topics/26-prometheus-grafana/README.md) |
| [PromQL functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Prometheus storage](https://prometheus.io/docs/prometheus/latest/storage/) | [26](../topics/26-prometheus-grafana/README.md) |
| [Proxmox VE documentation](https://pve.proxmox.com/pve-docs/) | [50](../topics/50-onprem-virtualization-windows/README.md) |
| [The SPACE of developer productivity (ACM Queue)](https://queue.acm.org/detail.cfm?id=3454124) | [01](../topics/01-devops-culture/README.md), [43](../topics/43-principal-engineering/README.md) |
| [DevEx: what actually drives productivity (ACM Queue)](https://queue.acm.org/detail.cfm?id=3595878) | [01](../topics/01-devops-culture/README.md), [45](../topics/45-developer-experience/README.md) |
| [The Raft consensus algorithm](https://raft.github.io/) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [Redis persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/) | [32](../topics/32-databases-data-reliability/README.md) |
| [Filesystem Hierarchy Standard 3.0](https://refspecs.linuxfoundation.org/FHS_3.0/fhs/index.html) | [02](../topics/02-linux-operating-systems/README.md) |
| [Reproducible Builds documentation](https://reproducible-builds.org/docs/) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [SOURCE_DATE_EPOCH specification](https://reproducible-builds.org/specs/source-date-epoch/) | [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [The Tail at Scale (Dean and Barroso)](https://research.google/pubs/the-tail-at-scale/) | [31](../topics/31-performance-capacity/README.md) |
| [PagerDuty incident response documentation](https://response.pagerduty.com/) | [29](../topics/29-incidents-oncall/README.md) |
| [Software Carbon Intensity specification](https://sci.greensoftware.foundation/) | [36](../topics/36-finops-sustainability/README.md) |
| [OpenSSF Scorecard](https://scorecard.dev/) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [Operator SDK: capability levels](https://sdk.operatorframework.io/docs/overview/operator-capabilities/) | [54](../topics/54-kubernetes-operators-crds/README.md) |
| [Semantic Versioning](https://semver.org/) | [04](../topics/04-git-collaboration/README.md), [06](../topics/06-builds-artifacts-dependencies/README.md) |
| [Sigma detection format](https://sigmahq.io/docs/) | [57](../topics/57-security-operations-incident-response/README.md) |
| [Metastable failures in distributed systems (HotOS 2021)](https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [Sloth](https://sloth.dev/) | [28](../topics/28-sre-slos-error-budgets/README.md) |
| [SLSA specifications](https://slsa.dev/spec/) | [06](../topics/06-builds-artifacts-dependencies/README.md), [11](../topics/11-ci-cd-design/README.md) |
| [SLSA v1.2 specification](https://slsa.dev/spec/v1.2/) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [SPDX](https://spdx.dev/) | [06](../topics/06-builds-artifacts-dependencies/README.md), [23](../topics/23-devsecops-supply-chain/README.md) |
| [OpenAPI specification](https://spec.openapis.org/oas/latest.html) | [48](../topics/48-http-api-reliability/README.md) |
| [SPIFFE and SPIRE](https://spiffe.io/docs/latest/) | [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [SPIFFE overview](https://spiffe.io/docs/latest/spiffe-about/overview/) | [22](../topics/22-iam-secrets/README.md) |
| [SPIFFE concepts](https://spiffe.io/docs/latest/spiffe-about/spiffe-concepts/) | [38](../topics/38-gateway-service-mesh/README.md) |
| [The Art of SLOs (Google)](https://sre.google/resources/practices-and-processes/art-of-slos/) | [28](../topics/28-sre-slos-error-budgets/README.md) |
| [Google SRE book: addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) | [30](../topics/30-resilience-disaster-recovery/README.md) |
| [Google SRE book: being on-call](https://sre.google/sre-book/being-on-call/) | [29](../topics/29-incidents-oncall/README.md) |
| [Google SRE book: communication and collaboration](https://sre.google/sre-book/communication-and-collaboration/) | [43](../topics/43-principal-engineering/README.md) |
| [Google SRE book: effective troubleshooting](https://sre.google/sre-book/effective-troubleshooting/) | [44](../topics/44-troubleshooting-method/README.md) |
| [Google SRE book: eliminating toil](https://sre.google/sre-book/eliminating-toil/) | [01](../topics/01-devops-culture/README.md), [28](../topics/28-sre-slos-error-budgets/README.md), [41](../topics/41-ai-assisted-operations/README.md) |
| [Google SRE book: embracing risk](https://sre.google/sre-book/embracing-risk/) | [28](../topics/28-sre-slos-error-budgets/README.md) |
| [Google SRE book: the evolving SRE engagement model (production readiness)](https://sre.google/sre-book/evolving-sre-engagement-model/) | [35](../topics/35-system-design-architecture/README.md) |
| [Google SRE book: handling overload](https://sre.google/sre-book/handling-overload/) | [31](../topics/31-performance-capacity/README.md) |
| [Google SRE book: managing incidents](https://sre.google/sre-book/managing-incidents/) | [29](../topics/29-incidents-oncall/README.md) |
| [Google SRE book: monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [Google SRE book: postmortem culture](https://sre.google/sre-book/postmortem-culture/) | [29](../topics/29-incidents-oncall/README.md) |
| [Google SRE book: release engineering](https://sre.google/sre-book/release-engineering/) | [14](../topics/14-release-engineering/README.md) |
| [Google SRE book: service level objectives](https://sre.google/sre-book/service-level-objectives/) | [28](../topics/28-sre-slos-error-budgets/README.md) |
| [Google SRE book: testing for reliability](https://sre.google/sre-book/testing-reliability/) | [30](../topics/30-resilience-disaster-recovery/README.md), [39](../topics/39-testing-quality/README.md) |
| [SRE workbook: alerting on SLOs](https://sre.google/workbook/alerting-on-slos/) | [28](../topics/28-sre-slos-error-budgets/README.md), [41](../topics/41-ai-assisted-operations/README.md) |
| [Google SRE workbook: canarying releases](https://sre.google/workbook/canarying-releases/) | [14](../topics/14-release-engineering/README.md) |
| [Google SRE workbook: data processing pipelines](https://sre.google/workbook/data-processing/) | [49](../topics/49-dataops-pipelines/README.md) |
| [SRE workbook: example error budget policy](https://sre.google/workbook/error-budget-policy/) | [28](../topics/28-sre-slos-error-budgets/README.md) |
| [SRE workbook: implementing SLOs](https://sre.google/workbook/implementing-slos/) | [28](../topics/28-sre-slos-error-budgets/README.md) |
| [SRE workbook: incident response](https://sre.google/workbook/incident-response/) | [29](../topics/29-incidents-oncall/README.md), [44](../topics/44-troubleshooting-method/README.md) |
| [SRE workbook: managing load](https://sre.google/workbook/managing-load/) | [31](../topics/31-performance-capacity/README.md) |
| [Google SRE workbook: non-abstract large system design](https://sre.google/workbook/non-abstract-design/) | [35](../topics/35-system-design-architecture/README.md) |
| [SRE workbook: on-call](https://sre.google/workbook/on-call/) | [29](../topics/29-incidents-oncall/README.md) |
| [Google SRE workbook: organizational change management](https://sre.google/workbook/organizational-change/) | [43](../topics/43-principal-engineering/README.md) |
| [SRE workbook: postmortem culture](https://sre.google/workbook/postmortem-culture/) | [29](../topics/29-incidents-oncall/README.md) |
| [StaffEng: staff archetypes](https://staffeng.com/guides/staff-archetypes/) | [43](../topics/43-principal-engineering/README.md) |
| [Kepler](https://sustainable-computing.io/) | [36](../topics/36-finops-sustainability/README.md) |
| [CNCF platform engineering maturity model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) | [34](../topics/34-platform-engineering/README.md) |
| [CNCF platforms white paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/) | [34](../topics/34-platform-engineering/README.md) |
| [Team Topologies: key concepts](https://teamtopologies.com/key-concepts) | [01](../topics/01-devops-culture/README.md), [34](../topics/34-platform-engineering/README.md) |
| [Terratest](https://terratest.gruntwork.io/) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [Testcontainers](https://testcontainers.com/) | [39](../topics/39-testing-quality/README.md) |
| [Google Testing Blog: flaky tests at Google](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html) | [11](../topics/11-ci-cd-design/README.md) |
| [Trunk-based development](https://trunkbaseddevelopment.com/) | [01](../topics/01-devops-culture/README.md) |
| [Use the Index, Luke](https://use-the-index-luke.com/) | [32](../topics/32-databases-data-reliability/README.md) |
| [Valkey documentation](https://valkey.io/docs/) | [32](../topics/32-databases-data-reliability/README.md) |
| [Vector documentation](https://vector.dev/docs/) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [Velero documentation](https://velero.io/docs/) | [09](../topics/09-kubernetes-production/README.md), [47](../topics/47-storage-backup/README.md) |
| [Core Web Vitals](https://web.dev/articles/vitals) | [31](../topics/31-performance-capacity/README.md) |
| [AICPA: SOC suite of services, including SOC 2](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2) | [58](../topics/58-compliance-audit-evidence/README.md) |
| [Atlassian incident management handbook](https://www.atlassian.com/incident-management/handbook) | [29](../topics/29-incidents-oncall/README.md) |
| [Brendan Gregg: flame graphs](https://www.brendangregg.com/flamegraphs.html) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [Brendan Gregg: Linux performance](https://www.brendangregg.com/linuxperf.html) | [02](../topics/02-linux-operating-systems/README.md), [59](../topics/59-linux-performance-tuning/README.md) |
| [Brendan Gregg: the USE method](https://www.brendangregg.com/usemethod.html) | [31](../topics/31-performance-capacity/README.md), [44](../topics/44-troubleshooting-method/README.md), [59](../topics/59-linux-performance-tuning/README.md) |
| [Checkov](https://www.checkov.io/) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [CISA Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | [23](../topics/23-devsecops-supply-chain/README.md), [57](../topics/57-security-operations-incident-response/README.md) |
| [CISA Zero Trust Maturity Model](https://www.cisa.gov/zero-trust-maturity-model) | [56](../topics/56-network-security-zero-trust/README.md) |
| [CIS Controls](https://www.cisecurity.org/controls) | [24](../topics/24-policy-security-governance/README.md) |
| [Conftest](https://www.conftest.dev/) | [16](../topics/16-terraform-opentofu-iac/README.md), [24](../topics/24-policy-security-governance/README.md) |
| [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) | [04](../topics/04-git-collaboration/README.md) |
| [DMTF Redfish](https://www.dmtf.org/standards/redfish) | [50](../topics/50-onprem-virtualization-windows/README.md) |
| [Envoy access log response flags](https://www.envoyproxy.io/docs/envoy/latest/configuration/observability/access_log/usage) | [38](../topics/38-gateway-service-mesh/README.md) |
| [Envoy: load balancing overview](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/overview) | [55](../topics/55-load-balancers-proxies/README.md) |
| [FinOps Framework](https://www.finops.org/framework/) | [36](../topics/36-finops-sustainability/README.md) |
| [FinOps unit economics capability](https://www.finops.org/framework/capabilities/unit-economics/) | [36](../topics/36-finops-sustainability/README.md) |
| [FinOps Framework phases](https://www.finops.org/framework/lifecycle/) | [36](../topics/36-finops-sustainability/README.md) |
| [FIRST CVSS v4.0](https://www.first.org/cvss/v4-0/) | [23](../topics/23-devsecops-supply-chain/README.md) |
| [FIRST EPSS](https://www.first.org/epss/) | [23](../topics/23-devsecops-supply-chain/README.md), [57](../topics/57-security-operations-incident-response/README.md) |
| [systemd execution and sandboxing options](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html) | [02](../topics/02-linux-operating-systems/README.md) |
| [systemd service units](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html) | [02](../topics/02-linux-operating-systems/README.md) |
| [systemd timers](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html) | [02](../topics/02-linux-operating-systems/README.md) |
| [GNU Bash manual](https://www.gnu.org/software/bash/manual/bash.html) | [05](../topics/05-scripting-automation/README.md) |
| [The PROXY protocol specification](https://www.haproxy.org/download/2.8/doc/proxy-protocol.txt) | [55](../topics/55-load-balancers-proxies/README.md) |
| [Design docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/) | [43](../topics/43-principal-engineering/README.md) |
| [Infracost](https://www.infracost.io/docs/) | [36](../topics/36-finops-sustainability/README.md) |
| [ISO/IEC 27001:2022](https://www.iso.org/standard/27001) | [58](../topics/58-compliance-audit-evidence/README.md) |
| [Jaeger documentation](https://www.jaegertracing.io/docs/) | [27](../topics/27-logging-tracing-profiling/README.md) |
| [Jenkins Pipeline documentation](https://www.jenkins.io/doc/book/pipeline/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [Jenkins: extending with shared libraries](https://www.jenkins.io/doc/book/pipeline/shared-libraries/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [Securing Jenkins](https://www.jenkins.io/doc/book/security/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [Jenkins controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [Jenkins LTS release line](https://www.jenkins.io/download/lts/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [Jenkins Configuration as Code](https://www.jenkins.io/projects/jcasc/) | [13](../topics/13-gitlab-jenkins/README.md) |
| [Linux manual pages](https://www.kernel.org/doc/man-pages/) | [02](../topics/02-linux-operating-systems/README.md) |
| [Learning from Incidents community](https://www.learningfromincidents.io/) | [29](../topics/29-incidents-oncall/README.md) |
| [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework) | [24](../topics/24-policy-security-governance/README.md), [57](../topics/57-security-operations-incident-response/README.md), [58](../topics/58-compliance-audit-evidence/README.md) |
| [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | [41](../topics/41-ai-assisted-operations/README.md) |
| [OpenCost](https://www.opencost.io/docs/) | [09](../topics/09-kubernetes-production/README.md) |
| [OPA policy language](https://www.openpolicyagent.org/docs/policy-language) | [24](../topics/24-policy-security-governance/README.md) |
| [OPA policy testing](https://www.openpolicyagent.org/docs/policy-testing) | [24](../topics/24-policy-security-governance/README.md) |
| [PCI Security Standards Council: document library](https://www.pcisecuritystandards.org/document_library/) | [58](../topics/58-compliance-audit-evidence/README.md) |
| [PgBouncer](https://www.pgbouncer.org/) | [32](../topics/32-databases-data-reliability/README.md) |
| [PostgreSQL: backup and restore](https://www.postgresql.org/docs/current/backup.html) | [32](../topics/32-databases-data-reliability/README.md), [47](../topics/47-storage-backup/README.md) |
| [PostgreSQL: continuous archiving and PITR](https://www.postgresql.org/docs/current/continuous-archiving.html) | [32](../topics/32-databases-data-reliability/README.md), [47](../topics/47-storage-backup/README.md) |
| [PostgreSQL: logical replication restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html) | [42](../topics/42-migration-modernization/README.md) |
| [PostgreSQL: logical replication](https://www.postgresql.org/docs/current/logical-replication.html) | [42](../topics/42-migration-modernization/README.md) |
| [PostgreSQL: the statistics collector and monitoring views](https://www.postgresql.org/docs/current/monitoring-stats.html) | [32](../topics/32-databases-data-reliability/README.md) |
| [PostgreSQL: concurrency control (MVCC)](https://www.postgresql.org/docs/current/mvcc.html) | [32](../topics/32-databases-data-reliability/README.md) |
| [PostgreSQL: routine vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) | [32](../topics/32-databases-data-reliability/README.md) |
| [PostgreSQL: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html) | [14](../topics/14-release-engineering/README.md) |
| [PostgreSQL: building indexes concurrently](https://www.postgresql.org/docs/current/sql-createindex.html#SQL-CREATEINDEX-CONCURRENTLY) | [14](../topics/14-release-engineering/README.md) |
| [PostgreSQL: using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) | [32](../topics/32-databases-data-reliability/README.md) |
| [RabbitMQ quorum queues](https://www.rabbitmq.com/docs/quorum-queues) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [RabbitMQ reliability guide](https://www.rabbitmq.com/docs/reliability) | [33](../topics/33-distributed-systems-messaging/README.md) |
| [RFC 1034: DNS concepts](https://www.rfc-editor.org/rfc/rfc1034) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 1035: DNS implementation](https://www.rfc-editor.org/rfc/rfc1035) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 1918: private address space](https://www.rfc-editor.org/rfc/rfc1918) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 2308: negative caching of DNS queries](https://www.rfc-editor.org/rfc/rfc2308) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 4632: CIDR](https://www.rfc-editor.org/rfc/rfc4632) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 5280: X.509 certificates](https://www.rfc-editor.org/rfc/rfc5280) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 5861: stale-while-revalidate and stale-if-error](https://www.rfc-editor.org/rfc/rfc5861) | [46](../topics/46-multiregion-edge/README.md) |
| [RFC 6749: The OAuth 2.0 authorization framework](https://www.rfc-editor.org/rfc/rfc6749) | [22](../topics/22-iam-secrets/README.md) |
| [RFC 7519: JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519) | [22](../topics/22-iam-secrets/README.md) |
| [RFC 7636: Proof Key for Code Exchange (PKCE)](https://www.rfc-editor.org/rfc/rfc7636) | [22](../topics/22-iam-secrets/README.md) |
| [RFC 791: Internet Protocol (IPv4)](https://www.rfc-editor.org/rfc/rfc791) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 8200: IPv6 specification](https://www.rfc-editor.org/rfc/rfc8200) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 8555: ACME](https://www.rfc-editor.org/rfc/rfc8555) | [60](../topics/60-pki-certificates-secrets-platforms/README.md) |
| [RFC 8594: the Sunset HTTP header field](https://www.rfc-editor.org/rfc/rfc8594) | [48](../topics/48-http-api-reliability/README.md) |
| [RFC 8659: DNS Certification Authority Authorization (CAA)](https://www.rfc-editor.org/rfc/rfc8659) | [56](../topics/56-network-security-zero-trust/README.md) |
| [RFC 8725: JSON Web Token best current practices](https://www.rfc-editor.org/rfc/rfc8725) | [22](../topics/22-iam-secrets/README.md) |
| [RFC 9000: QUIC](https://www.rfc-editor.org/rfc/rfc9000) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 9110: HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110) | [03](../topics/03-networking-dns-tls/README.md), [48](../topics/48-http-api-reliability/README.md) |
| [RFC 9111: HTTP caching](https://www.rfc-editor.org/rfc/rfc9111) | [46](../topics/46-multiregion-edge/README.md), [48](../topics/48-http-api-reliability/README.md) |
| [RFC 9114: HTTP/3](https://www.rfc-editor.org/rfc/rfc9114) | [03](../topics/03-networking-dns-tls/README.md), [48](../topics/48-http-api-reliability/README.md) |
| [RFC 9293: Transmission Control Protocol](https://www.rfc-editor.org/rfc/rfc9293) | [03](../topics/03-networking-dns-tls/README.md) |
| [RFC 9457: Problem Details for HTTP APIs](https://www.rfc-editor.org/rfc/rfc9457) | [48](../topics/48-http-api-reliability/README.md) |
| [RFC 9700: Best current practice for OAuth 2.0 security](https://www.rfc-editor.org/rfc/rfc9700) | [22](../topics/22-iam-secrets/README.md) |
| [RFC 9745: the Deprecation HTTP response header field](https://www.rfc-editor.org/rfc/rfc9745) | [48](../topics/48-http-api-reliability/README.md) |
| [Atlantis](https://www.runatlantis.io/) | [16](../topics/16-terraform-opentofu-iac/README.md) |
| [ShellCheck](https://www.shellcheck.net/) | [05](../topics/05-scripting-automation/README.md) |
| [tcpdump manual](https://www.tcpdump.org/manpages/tcpdump.1.html) | [03](../topics/03-networking-dns-tls/README.md) |
| [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/) | [24](../topics/24-policy-security-governance/README.md) |
| [W3C Baggage](https://www.w3.org/TR/baggage/) | [25](../topics/25-observability-opentelemetry/README.md) |
| [W3C Trace Context](https://www.w3.org/TR/trace-context/) | [25](../topics/25-observability-opentelemetry/README.md) |

## Updating the review record

When you refresh a claim, record the date, the URL, the exact claim checked, the version it applies to, and any disagreement between sources. Prefer release notes and documentation for the matching version over announced schedules, and keep uncertainty visible rather than picking the convenient answer.
