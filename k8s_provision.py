#!/usr/bin/env python3
"""
Kubernetes Namespace Provisioning Tool
Self-service namespace creation with resource quotas and security policies
"""

import click
import yaml
import sys
from pathlib import Path
from datetime import datetime

class NamespaceProvisioner:
    """Provisions Kubernetes namespaces with quotas and policies"""
    
    def __init__(self):
        self.templates_dir = Path(__file__).parent / 'templates'
    
    def load_template(self, template_name):
        """Load a YAML template"""
        template_path = self.templates_dir / template_name
        try:
            with open(template_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            click.echo(f"✗ Error: Template not found: {template_path}", err=True)
            sys.exit(1)
    
    def create_namespace(self, name, team, env='dev', cost_center=None):
        """Generate namespace YAML"""
        template = self.load_template('namespace.yaml')
        
        # Update metadata
        template['metadata']['name'] = f"{team}-{name}-{env}"
        template['metadata']['labels']['team'] = team
        template['metadata']['labels']['environment'] = env
        template['metadata']['labels']['app'] = name
        
        if cost_center:
            template['metadata']['labels']['cost-center'] = cost_center
        
        return template
    
    def create_resource_quota(self, name, team, env, cpu_quota, memory_quota, pods_quota):
        """Generate resource quota YAML"""
        template = self.load_template('resource-quota.yaml')
        
        # Update metadata
        namespace = f"{team}-{name}-{env}"
        template['metadata']['name'] = f"{namespace}-quota"
        template['metadata']['namespace'] = namespace
        
        # Update quotas
        template['spec']['hard']['requests.cpu'] = str(cpu_quota)
        template['spec']['hard']['requests.memory'] = memory_quota
        template['spec']['hard']['limits.cpu'] = str(cpu_quota * 2)
        template['spec']['hard']['limits.memory'] = memory_quota
        template['spec']['hard']['pods'] = str(pods_quota)
        
        return template
    
    def create_network_policy(self, name, team, env):
        """Generate network policy YAML"""
        template = self.load_template('network-policy.yaml')
        
        # Update metadata
        namespace = f"{team}-{name}-{env}"
        template['metadata']['name'] = f"{namespace}-network-policy"
        template['metadata']['namespace'] = namespace
        
        return template
    
    def create_limit_range(self, name, team, env, default_cpu, default_memory, max_cpu, max_memory):
        """Generate limit range YAML"""
        template = self.load_template('limit-range.yaml')
        
        # Update metadata
        namespace = f"{team}-{name}-{env}"
        template['metadata']['name'] = f"{namespace}-limits"
        template['metadata']['namespace'] = namespace
        
        # Update limits
        template['spec']['limits'][0]['default']['cpu'] = default_cpu
        template['spec']['limits'][0]['default']['memory'] = default_memory
        template['spec']['limits'][0]['max']['cpu'] = max_cpu
        template['spec']['limits'][0]['max']['memory'] = max_memory
        
        return template
    
    def write_yaml(self, resources, output_dir):
        """Write resources to YAML files"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        files = []
        for resource_type, resource in resources.items():
            filename = f"{resource_type}.yaml"
            filepath = output_path / filename
            
            with open(filepath, 'w') as f:
                yaml.dump(resource, f, default_flow_style=False)
            
            files.append(str(filepath))
            click.echo(f"✓ Generated: {filepath}")
        
        return files
    
    def generate_kubectl_commands(self, namespace_name, files):
        """Generate kubectl apply commands"""
        commands = []
        commands.append(f"# Apply resources for namespace: {namespace_name}")
        
        for file in files:
            commands.append(f"kubectl apply -f {file}")
        
        commands.append(f"\n# Verify namespace")
        commands.append(f"kubectl get namespace {namespace_name}")
        commands.append(f"kubectl describe namespace {namespace_name}")
        
        return "\n".join(commands)


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    Kubernetes Namespace Provisioning Tool
    
    Automatically provision namespaces with:
    - Resource quotas (CPU, memory, pods)
    - Network policies (deny-all by default)
    - Limit ranges (per-pod limits)
    - Cost tracking labels
    """
    pass


@cli.command()
@click.argument('name')
@click.option('--team', required=True, help='Team name (e.g., engineering, data)')
@click.option('--env', default='dev', help='Environment (dev, staging, prod)')
@click.option('--cost-center', help='Cost center for billing attribution')
@click.option('--cpu-quota', default=10, help='CPU quota in cores (default: 10)')
@click.option('--memory-quota', default='20Gi', help='Memory quota (default: 20Gi)')
@click.option('--pods-quota', default=50, help='Max number of pods (default: 50)')
@click.option('--default-cpu', default='500m', help='Default CPU per container (default: 500m)')
@click.option('--default-memory', default='512Mi', help='Default memory per container (default: 512Mi)')
@click.option('--max-cpu', default='2', help='Max CPU per container (default: 2)')
@click.option('--max-memory', default='4Gi', help='Max memory per container (default: 4Gi)')
@click.option('--output', default='./k8s-manifests', help='Output directory (default: ./k8s-manifests)')
@click.option('--dry-run', is_flag=True, help='Generate YAML without applying')
def create(name, team, env, cost_center, cpu_quota, memory_quota, pods_quota,
          default_cpu, default_memory, max_cpu, max_memory, output, dry_run):
    """
    Create a new Kubernetes namespace with resource quotas and policies.
    
    Example:
        k8s-provision create my-app --team engineering --env prod
    """
    click.echo("\n" + "=" * 60)
    click.echo("  Kubernetes Namespace Provisioning")
    click.echo("=" * 60 + "\n")
    
    provisioner = NamespaceProvisioner()
    
    # Generate namespace name
    namespace_name = f"{team}-{name}-{env}"
    
    click.echo(f"📦 Creating namespace: {namespace_name}")
    click.echo(f"   Team: {team}")
    click.echo(f"   Environment: {env}")
    if cost_center:
        click.echo(f"   Cost Center: {cost_center}")
    click.echo()
    
    # Generate resources
    resources = {}
    
    click.echo("🔧 Generating resources...")
    
    # 1. Namespace
    resources['namespace'] = provisioner.create_namespace(name, team, env, cost_center)
    click.echo(f"   ✓ Namespace configuration")
    
    # 2. Resource Quota
    resources['resource-quota'] = provisioner.create_resource_quota(
        name, team, env, cpu_quota, memory_quota, pods_quota
    )
    click.echo(f"   ✓ Resource quota: {cpu_quota} CPU, {memory_quota} memory, {pods_quota} pods")
    
    # 3. Network Policy
    resources['network-policy'] = provisioner.create_network_policy(name, team, env)
    click.echo(f"   ✓ Network policy: deny-all by default")
    
    # 4. Limit Range
    resources['limit-range'] = provisioner.create_limit_range(
        name, team, env, default_cpu, default_memory, max_cpu, max_memory
    )
    click.echo(f"   ✓ Limit range: default {default_cpu}/{default_memory}, max {max_cpu}/{max_memory}")
    
    click.echo()
    
    # Write YAML files
    click.echo(f"💾 Writing YAML files to: {output}")
    files = provisioner.write_yaml(resources, output)
    click.echo()
    
    # Generate kubectl commands
    commands = provisioner.generate_kubectl_commands(namespace_name, files)
    
    if dry_run:
        click.echo("🔍 DRY RUN - Resources generated but not applied")
        click.echo()
        click.echo("To apply these resources, run:")
        click.echo(commands)
    else:
        click.echo("📋 To apply these resources:")
        click.echo(commands)
    
    click.echo()
    click.echo("=" * 60)
    click.echo("✓ Success! Namespace configuration ready")
    click.echo("=" * 60 + "\n")


@cli.command()
@click.option('--team', help='Filter by team')
@click.option('--env', help='Filter by environment')
def list(team, env):
    """
    List provisioned namespaces.
    
    Example:
        k8s-provision list --team engineering
    """
    click.echo("\n📋 Listing namespaces...\n")
    
    # This would connect to Kubernetes API
    # For demo, we'll show the command
    cmd = "kubectl get namespaces"
    
    if team:
        cmd += f" -l team={team}"
    if env:
        cmd += f" -l environment={env}"
    
    click.echo(f"Run: {cmd}")
    click.echo("\nNote: This tool generates YAML. Use kubectl to list actual namespaces.")


@cli.command()
@click.argument('name')
@click.option('--team', required=True, help='Team name')
@click.option('--env', default='dev', help='Environment')
@click.confirmation_option(prompt='Are you sure you want to delete this namespace?')
def delete(name, team, env):
    """
    Delete a namespace and all its resources.
    
    Example:
        k8s-provision delete my-app --team engineering
    """
    namespace_name = f"{team}-{name}-{env}"
    
    click.echo(f"\n🗑️  Deleting namespace: {namespace_name}")
    click.echo(f"\nRun: kubectl delete namespace {namespace_name}")
    click.echo("\nWarning: This will delete ALL resources in the namespace!")


@cli.command()
def info():
    """Show information about default quotas and limits."""
    click.echo("\n" + "=" * 60)
    click.echo("  Default Resource Quotas and Limits")
    click.echo("=" * 60 + "\n")
    
    click.echo("📊 Resource Quota Defaults:")
    click.echo("   CPU:    10 cores total")
    click.echo("   Memory: 20Gi total")
    click.echo("   Pods:   50 pods max")
    click.echo()
    
    click.echo("📏 Limit Range Defaults:")
    click.echo("   Default CPU per container:    500m (0.5 cores)")
    click.echo("   Default Memory per container: 512Mi")
    click.echo("   Max CPU per container:        2 cores")
    click.echo("   Max Memory per container:     4Gi")
    click.echo()
    
    click.echo("🔒 Security:")
    click.echo("   Network Policy: Deny-all by default")
    click.echo("   Labels: team, environment, app, cost-center")
    click.echo()
    
    click.echo("💰 Cost Estimation (AWS EKS, us-east-1):")
    click.echo("   10 cores × $73/month:  $730/month")
    click.echo("   20Gi memory × $10/GB:  $200/month")
    click.echo("   Total namespace max:   $930/month")
    click.echo()
    
    click.echo("=" * 60 + "\n")


if __name__ == '__main__':
    cli()