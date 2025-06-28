# Load Kubernetes resources
k8s_yaml('kubernetes/postgres/deployment.yaml')
k8s_yaml('kubernetes/postgres/service.yaml')
k8s_yaml('kubernetes/django/deployment.yaml')
k8s_yaml('kubernetes/django/service.yaml')
k8s_yaml('kubernetes/django/migration.yaml')
k8s_yaml('kubernetes/django/createsuperuser.yaml')

k8s_yaml('kubernetes/prometheus/configmap.yaml')
k8s_yaml('kubernetes/prometheus/deployment.yaml')
k8s_yaml('kubernetes/prometheus/prometheus-targets-pvc.yaml')
k8s_yaml('kubernetes/prometheus/service.yaml')


k8s_yaml('kubernetes/grafana/deployment.yaml')
k8s_yaml('kubernetes/grafana/service.yaml')

k8s_yaml('kubernetes/wireguard')
k8s_resource('wireguard')


k8s_resource('django-app', port_forwards=8000, links=['http://localhost:8000/view_devices'])
docker_build('your-django-image', '.')
