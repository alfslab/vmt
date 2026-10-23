# alfslab-operator

This repository is installable via [alfslab-operator](https://github.com/alfslab/operator).

## Index

See `.openshift-app.yaml` for `sourceType` and manifest `path`.

## Deploy with the operator

```yaml
apiVersion: apps.alfslab.io/v1alpha1
kind: OpenShiftAppDeploy
metadata:
  name: amt
spec:
  app:
    repo: alfslab/amt
    ref: main
    path: deploy/openshift
    sourceType: kustomize
  project:
    name: alfslab-amt
    create: true
    manageLifecycle: true
```

## Image

Default image in `deploy/openshift`: `quay.io/abach/alfs-migration-toolkit:latest`

Build/push if needed:

```bash
podman build -t quay.io/abach/alfs-migration-toolkit:latest .
podman push quay.io/abach/alfs-migration-toolkit:latest
```
