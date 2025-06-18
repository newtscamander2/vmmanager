# Tiltfile
k8s_yaml('kubernetes/postgres/deployment.yaml')
k8s_yaml('kubernetes/postgres/service.yaml')
k8s_yaml('kubernetes/django/deployment.yaml')
k8s_yaml('kubernetes/django/service.yaml')
k8s_yaml('kubernetes/prometheus/configmap.yaml')
k8s_yaml('kubernetes/prometheus/deployment.yaml')
k8s_yaml('kubernetes/prometheus/service.yaml')
k8s_yaml('kubernetes/grafana/deployment.yaml')
k8s_yaml('kubernetes/grafana/service.yaml')

k8s_resource('django-app', links=['http://vmmanager.local:30080/view_devices'])



docker_build('your-django-image', '.')