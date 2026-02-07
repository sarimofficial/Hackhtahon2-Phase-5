#!/bin/bash
set -e

echo "🔍 Verifying Monitoring Infrastructure"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PASSED=0
FAILED=0

# Function to check test result
check_result() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✅ PASS${NC}: $2"
        ((PASSED++))
    else
        echo -e "${RED}❌ FAIL${NC}: $2"
        ((FAILED++))
    fi
}

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 1: Check monitoring namespace exists"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
kubectl get namespace monitoring &> /dev/null
check_result $? "Monitoring namespace exists"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 2: Check Prometheus pods are running"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
PROMETHEUS_PODS=$(kubectl get pods -n monitoring -l app.kubernetes.io/name=prometheus --field-selector=status.phase=Running --no-headers 2>/dev/null | wc -l)
if [ "$PROMETHEUS_PODS" -gt 0 ]; then
    check_result 0 "Prometheus pods running ($PROMETHEUS_PODS pods)"
else
    check_result 1 "Prometheus pods not running"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 3: Check Grafana pod is running"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
GRAFANA_PODS=$(kubectl get pods -n monitoring -l app.kubernetes.io/name=grafana --field-selector=status.phase=Running --no-headers 2>/dev/null | wc -l)
if [ "$GRAFANA_PODS" -gt 0 ]; then
    check_result 0 "Grafana pod running"
else
    check_result 1 "Grafana pod not running"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 4: Check Loki pod is running"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
LOKI_PODS=$(kubectl get pods -n monitoring -l app.kubernetes.io/name=loki --field-selector=status.phase=Running --no-headers 2>/dev/null | wc -l)
if [ "$LOKI_PODS" -gt 0 ]; then
    check_result 0 "Loki pod running"
else
    check_result 1 "Loki pod not running"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 5: Check Prometheus service is accessible"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
kubectl get svc prometheus-server -n monitoring &> /dev/null
check_result $? "Prometheus service exists"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 6: Check Grafana service is accessible"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
kubectl get svc grafana -n monitoring &> /dev/null
check_result $? "Grafana service exists"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 7: Check if todo namespace exists (for app services)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if kubectl get namespace todo &> /dev/null; then
    check_result 0 "Todo namespace exists"

    # Check if services are deployed
    echo ""
    echo "Checking deployed services in todo namespace:"
    BACKEND_PODS=$(kubectl get pods -n todo -l app.kubernetes.io/name=backend --no-headers 2>/dev/null | wc -l)
    NOTIFICATION_PODS=$(kubectl get pods -n todo -l app.kubernetes.io/name=notification-service --no-headers 2>/dev/null | wc -l)
    RECURRING_PODS=$(kubectl get pods -n todo -l app.kubernetes.io/name=recurring-service --no-headers 2>/dev/null | wc -l)

    if [ "$BACKEND_PODS" -gt 0 ]; then
        echo -e "${GREEN}  ✓${NC} Backend service deployed ($BACKEND_PODS pods)"
    else
        echo -e "${YELLOW}  ⚠${NC} Backend service not deployed"
    fi

    if [ "$NOTIFICATION_PODS" -gt 0 ]; then
        echo -e "${GREEN}  ✓${NC} Notification service deployed ($NOTIFICATION_PODS pods)"
    else
        echo -e "${YELLOW}  ⚠${NC} Notification service not deployed"
    fi

    if [ "$RECURRING_PODS" -gt 0 ]; then
        echo -e "${GREEN}  ✓${NC} Recurring service deployed ($RECURRING_PODS pods)"
    else
        echo -e "${YELLOW}  ⚠${NC} Recurring service not deployed"
    fi
else
    check_result 1 "Todo namespace does not exist (deploy services first)"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 8: Check Prometheus targets (if services deployed)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if kubectl get namespace todo &> /dev/null; then
    echo "Checking for pods with Prometheus scrape annotations..."
    ANNOTATED_PODS=$(kubectl get pods -n todo -o json 2>/dev/null | jq -r '.items[] | select(.metadata.annotations."prometheus.io/scrape" == "true") | .metadata.name' | wc -l)

    if [ "$ANNOTATED_PODS" -gt 0 ]; then
        check_result 0 "Found $ANNOTATED_PODS pods with Prometheus scrape annotations"
        echo ""
        echo "Pods with scrape annotations:"
        kubectl get pods -n todo -o json 2>/dev/null | jq -r '.items[] | select(.metadata.annotations."prometheus.io/scrape" == "true") | "  - " + .metadata.name'
    else
        check_result 1 "No pods with Prometheus scrape annotations found"
    fi
else
    echo -e "${YELLOW}⚠ Skipped${NC}: Todo namespace not found"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 9: Check alert rules ConfigMap"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if kubectl get configmap prometheus-alerts -n monitoring &> /dev/null; then
    check_result 0 "Alert rules ConfigMap exists"
    ALERT_FILES=$(kubectl get configmap prometheus-alerts -n monitoring -o json | jq -r '.data | keys[]' | wc -l)
    echo "  Alert rule files: $ALERT_FILES"
else
    check_result 1 "Alert rules ConfigMap not found"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test 10: Check persistent volumes"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
PVC_COUNT=$(kubectl get pvc -n monitoring --no-headers 2>/dev/null | wc -l)
PVC_BOUND=$(kubectl get pvc -n monitoring --field-selector=status.phase=Bound --no-headers 2>/dev/null | wc -l)

if [ "$PVC_COUNT" -gt 0 ]; then
    if [ "$PVC_BOUND" -eq "$PVC_COUNT" ]; then
        check_result 0 "All PVCs bound ($PVC_BOUND/$PVC_COUNT)"
    else
        check_result 1 "Some PVCs not bound ($PVC_BOUND/$PVC_COUNT)"
    fi
else
    check_result 1 "No PVCs found"
fi
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 Test Summary"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed!${NC}"
    echo ""
    echo "📋 Next Steps:"
    echo "1. Port-forward Prometheus to access UI:"
    echo "   kubectl port-forward -n monitoring svc/prometheus-server 9090:80"
    echo ""
    echo "2. Port-forward Grafana to access UI:"
    echo "   kubectl port-forward -n monitoring svc/grafana 3000:80"
    echo "   Login: admin / admin"
    echo ""
    echo "3. Import dashboards from k8s/monitoring/dashboards/"
    echo ""
    echo "4. If services not deployed, deploy them:"
    echo "   ./deploy-all.sh"
    echo ""
    exit 0
else
    echo -e "${RED}❌ Some tests failed. Please check the output above.${NC}"
    echo ""
    echo "🔍 Troubleshooting:"
    echo "1. Check pod status: kubectl get pods -n monitoring"
    echo "2. Check pod logs: kubectl logs -n monitoring <pod-name>"
    echo "3. Check events: kubectl get events -n monitoring --sort-by='.lastTimestamp'"
    echo ""
    exit 1
fi
