---
name: aws-architecture-diagram
description: Generate AWS architecture diagrams as Mermaid flowcharts with nested account/VPC subgraphs, numbered data-flow steps, and same-account placement. Use only when explicitly invoked to analyse Terraform, CDK, or CloudFormation, or to brainstorm a stack. Writes a markdown file with a mermaid fence. Do not produce draw.io, diagrams.net, or .drawio files.
disable-model-invocation: true
---

# AWS Architecture Diagram

Draw an AWS architecture as a Mermaid flowchart, from the Terraform, CDK or CloudFormation in the repository, or from a stack you brainstorm with the user. When brainstorming, ask about the purpose, services, scale, security and traffic, and propose the architecture before you draw it.

Do not write draw.io XML, `.drawio` files or diagrams.net URLs, and do not require an AWS plugin. Do not run `terraform apply` or edit infrastructure.

## Output

Write a new `.foundry/architecture-diagrams/<descriptive-name>.md` in kebab case, unless the user asked to update an existing diagram. Do not commit it unless the user asks. It holds a title, a one-line subtitle, the `mermaid` fence and, when there is a legend, the same numbered steps as Markdown below the fence.

Reply with the file path, the services shown, alt text under 100 characters and the mermaid fence.

## Drawing conventions

- Use `flowchart TB`, or `LR` only when the user asks for a wide pipeline.
- Nest subgraphs for real boundaries only: `AWS Cloud`, region, VPC, subnet, cluster.
- All compute that runs in the account goes inside `AWS Cloud`, in its VPC. Only users, on-premises systems and third-party SaaS sit outside.
- Isolated VPCs are sibling subgraphs in the same `AWS Cloud`. Draw cross-VPC traffic that goes through SQS or S3 through those services. Show peering, internet gateways and NAT gateways only when the infrastructure has them.
- Regional services (S3, SQS, ECR, Route 53) sit in `AWS Cloud` but outside the VPCs, unless the user asked to show VPC endpoints.
- Edges join service nodes, not subgraphs, and primary edges are numbered: `ecsApi -->|"2. enqueue"| sqs`. Every service has at least one numbered edge, except auxiliary ones (CloudWatch, CloudTrail, X-Ray, IAM): omit those, or put them in a dashed subgraph with no edges.
- With 7 or more services, or branching paths, add a `Flow` legend subgraph that lists the numbered steps, unless the user declines it.
- Quote every label, use no HTML in labels, and never use `end` as a node ID.
