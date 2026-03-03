#!/bin/bash
# Example Usage

echo "Example 1: Basic namespace"
echo "$ python3 k8s_provision.py create my-app --team engineering"
echo ""

echo "Example 2: Production with cost center"
echo "$ python3 k8s_provision.py create api-service \\"
echo "    --team engineering \\"
echo "    --env prod \\"
echo "    --cost-center eng-platform"
echo ""

echo "Example 3: Custom quotas"
echo "$ python3 k8s_provision.py create data-pipeline \\"
echo "    --team data \\"
echo "    --cpu-quota 20 \\"
echo "    --memory-quota 40Gi"
echo ""

echo "For more: python3 k8s_provision.py --help"
