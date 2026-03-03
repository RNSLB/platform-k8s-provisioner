# Kubernetes Namespace Provisioning Tool

Self-service namespace creation with resource quotas and security policies.

## Features

- 🚀 **Self-Service** - Teams provision namespaces themselves
- 💰 **Cost Control** - Automatic resource quotas
- 🔒 **Security** - Deny-all network policies by default
- 📊 **Visibility** - Cost tracking labels
- ⚡ **Fast** - 5 seconds vs 30 minutes manual work

## Quick Start
```bash
# Install dependencies
pip3 install -r requirements.txt

# Create a namespace
python3 k8s_provision.py create my-app --team engineering

# Generate YAML without applying
python3 k8s_provision.py create my-app --team engineering --dry-run

# Show default quotas
python3 k8s_provision.py info
```

## Usage

### Create Namespace
```bash
# Basic - development environment
python3 k8s_provision.py create my-app --team engineering

# Production with cost center
python3 k8s_provision.py create api-service \
  --team engineering \
  --env prod \
  --cost-center eng-platform

# Custom resource quotas
python3 k8s_provision.py create data-pipeline \
  --team data \
  --cpu-quota 20 \
  --memory-quota 40Gi \
  --pods-quota 100
```

### What Gets Created

Each namespace includes:

**1. Namespace** with labels:
- team (for attribution)
- environment (dev/staging/prod)
- app (application name)
- cost-center (optional)

**2. Resource Quota:**
- CPU: 10 cores (default)
- Memory: 20Gi (default)
- Pods: 50 (default)

**3. Network Policy:**
- Deny all ingress by default
- Deny all egress by default
- Teams add allow rules as needed

**4. Limit Range:**
- Default: 500m CPU, 512Mi memory per container
- Max: 2 cores CPU, 4Gi memory per container

## Default Quotas
```bash
$ python3 k8s_provision.py info

📊 Resource Quota Defaults:
   CPU:    10 cores total
   Memory: 20Gi total
   Pods:   50 pods max

📏 Limit Range Defaults:
   Default CPU per container:    500m (0.5 cores)
   Default Memory per container: 512Mi
   Max CPU per container:        2 cores
   Max Memory per container:     4Gi

🔒 Security:
   Network Policy: Deny-all by default

💰 Cost Estimation (AWS EKS, us-east-1):
   10 cores × $73/month:  $730/month
   20Gi memory × $10/GB:  $200/month
   Total namespace max:   $930/month
```

## Why This Matters

### Before (Manual Process)
1. Developer files ticket: "Need a namespace"
2. Wait 2-3 days
3. Platform engineer manually:
   - Creates namespace
   - Copies YAML from old namespace
   - Edits team name, quotas
   - Applies to cluster
4. Time: 30 minutes per namespace

### After (Self-Service)
1. Developer runs: `k8s-provision create my-app --team engineering`
2. Tool generates namespace with quotas and policies
3. Time: 5 seconds

**Result:**
- 99% time savings
- Zero errors (templated)
- Consistent configuration
- No platform team bottleneck

## Platform Engineering Principles

### 1. Self-Service with Guardrails
Teams don't wait for tickets. But they can't accidentally use all cluster resources.

### 2. Security by Default
Network policy denies all traffic by default. Teams explicitly allow what they need.

### 3. Cost Transparency
Every namespace labeled for cost attribution. Resource quotas prevent surprise bills.

### 4. Standardization
Every namespace has the same structure. No snowflakes.

## Architecture
CLI Tool (k8s_provision.py)
↓
Parse arguments
Validate inputs
↓
Load YAML templates
Inject values
↓
Generate 4 YAML files:

namespace.yaml
resource-quota.yaml
network-policy.yaml
limit-range.yaml
↓
Write to output directory
↓
Show kubectl commands
## Testing Locally
```bash
# Generate YAML
python3 k8s_provision.py create test-app --team engineering --dry-run

# Check generated files
ls k8s-manifests/
cat k8s-manifests/namespace.yaml
```

## Interview Talking Points

"I built a Kubernetes namespace provisioning tool that enables self-service with guardrails. Teams run one command and get a namespace with resource quotas to prevent runaway costs, network policies for security by default, and cost tracking labels. It shifts namespace provisioning from a 2-3 day ticket queue to a 5-second self-service operation. This is platform engineering - removing toil while enforcing standards."

## Technology

- **Python 3.11+**
- **Click** - CLI framework
- **PyYAML** - YAML processing
- **Kubernetes** - Target platform

## License

MIT
