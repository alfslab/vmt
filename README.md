<p align="center">
  <img src="assets/virtual-migration-toolkit.svg" alt="VirtualMigrationToolkit logo" width="88">
</p>

# VirtualMigrationToolkit

VirtualMigrationToolkit is a Streamlit application for assessing VMware
environments and planning migrations to Red Hat OpenShift Virtualization.
It reads RVTools exports or vCenter data, evaluates virtual machines, estimates
OpenShift cluster capacity, and generates migration plans and prototype-cluster
configuration.

The application uses a PatternFly 6-inspired Red Hat interface and supports
English, German, and French.

## What the application provides

- Import from RVTools XLSX/CSV exports or a live vCenter connection
- VM inventory, operating-system analysis, and migration recommendations
- OpenShift worker, CPU, memory, and VM-density sizing
- OpenShift Data Foundation capacity planning
- High-availability and network topology recommendations
- Phased migration plans with risks and mitigation guidance
- Prototype OpenShift installation configuration for AWS, Azure, IBM Cloud,
  and bare metal
- Markdown and configuration downloads

## Requirements

Choose one of the following runtime options:

- Docker 24 or newer
- Podman 4 or newer
- Python 3.12 for direct local development

For OpenShift deployment you also need:

- Access to an OpenShift 4 cluster
- The OpenShift CLI (`oc`)
- Permission to create projects, builds, secrets, deployments, services, and
  routes

## Quick start with Python

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.lock
./run.sh
```

Open [http://localhost:8501](http://localhost:8501).

`requirements.txt` lists the direct dependencies. `requirements.lock`
contains the complete pinned dependency set used by CI and container builds.

## Build and run as a container image

The same Dockerfile works with Docker and Podman. The resulting image is
built on Red Hat UBI 10 Python 3.12 Minimal, is compatible with OpenShift's
restricted security context, and runs as a non-root user. Graphviz is installed
from signed UBI RPMs in a build stage so the runtime keeps accurate package
metadata for Quay/Clair vulnerability matching.

### Build with Podman

```bash
podman build --format docker +  --tag virtual-migration-toolkit:latest +  .
```

### Build with Docker

```bash
docker build +  --tag virtual-migration-toolkit:latest +  .
```

### Run locally with Podman

```bash
podman run --rm +  --name virtual-migration-toolkit +  --publish 8501:8501 +  virtual-migration-toolkit:latest
```

For Docker, replace `podman` with `docker`.

Open [http://localhost:8501](http://localhost:8501). The container exposes the
Streamlit service on port `8501`.

### Run with access-token protection

Cluster deployments require an access token. The same behavior can be tested
locally:

```bash
export VMT_ACCESS_TOKEN="$(openssl rand -base64 32)"
printf 'Access token: %s\n' "$VMT_ACCESS_TOKEN"

podman run --rm +  --name virtual-migration-toolkit +  --publish 8501:8501 +  --env AMT_REQUIRE_AUTH=true +  --env AMT_ACCESS_TOKEN="$VMT_ACCESS_TOKEN" +  virtual-migration-toolkit:latest
```

Do not store a real access token in the repository or bake it into the image.

### Check container health

```bash
curl --fail http://localhost:8501/_stcore/health
```

The response should be `ok`. The Dockerfile also includes a container
health check against this endpoint.

### Publish the image to a registry

Replace the example registry and account before running these commands:

```bash
export VMT_IMAGE="quay.io/your-account/virtual-migration-toolkit:latest"

podman login quay.io
podman tag virtual-migration-toolkit:latest "$VMT_IMAGE"
podman push "$VMT_IMAGE"
```

The same workflow works with another OCI registry such as the GitHub Container
Registry or an internal enterprise registry.

## Deploy on OpenShift

The canonical deployment manifests are in [openshift](openshift/). They create:

- An ImageStream named `virtual-migration-toolkit`
- A single-replica Deployment with restricted security settings
- A ClusterIP Service
- An edge-terminated HTTPS Route with WebSocket-friendly sticky sessions
- Readiness and liveness probes

The manifests target the `vma` namespace. If another namespace is required,
change `namespace` in `openshift/kustomization.yaml` and the image reference
in `openshift/deployment.yaml`.

### Option A: build the image inside OpenShift

This option sends the repository to an OpenShift binary Docker build and stores
the image in the cluster's internal registry.

1. Log in and select or create the project:

   ```bash
   oc login --server=https://api.example.com:6443 --token=YOUR_TOKEN

   oc get project vma >/dev/null 2>&1 +     && oc project vma +     || oc new-project vma --display-name="Virtual Migration Toolkit"
   ```

2. Create the binary build configuration:

   ```bash
   oc new-build +     --name=virtual-migration-toolkit +     --binary +     --strategy=docker
   ```

   If the BuildConfig already exists, skip this command.

3. Build the image from the current repository:

   ```bash
   oc start-build virtual-migration-toolkit +     --from-dir=. +     --follow
   ```

4. Create the application access-token secret:

   ```bash
   export VMT_ACCESS_TOKEN="$(openssl rand -base64 32)"
   printf 'Application access token: %s\n' "$VMT_ACCESS_TOKEN"

   oc create secret generic amt-access +     --from-literal=access-token="$VMT_ACCESS_TOKEN" +     --dry-run=client +     --output=yaml +     | oc apply -f -
   ```

5. Apply the OpenShift resources:

   ```bash
   oc apply -k openshift/
   oc rollout status deployment/virtual-migration-toolkit --timeout=5m
   ```

6. Open the application:

   ```bash
   export VMT_ROUTE="$(
     oc get route virtual-migration-toolkit +       --output=jsonpath='https://{.spec.host}'
   )"
   printf 'VirtualMigrationToolkit: %s\n' "$VMT_ROUTE"
   ```

Enter the generated application access token on the sign-in screen.

### Option B: deploy an image from an external registry

First push the image as described in
[Publish the image to a registry](#publish-the-image-to-a-registry). Then:

```bash
oc project vma

export VMT_ACCESS_TOKEN="$(openssl rand -base64 32)"
oc create secret generic amt-access +  --from-literal=access-token="$VMT_ACCESS_TOKEN" +  --dry-run=client +  --output=yaml +  | oc apply -f -

oc apply -k openshift/

oc set image deployment/virtual-migration-toolkit +  app=quay.io/your-account/virtual-migration-toolkit:latest

oc rollout status deployment/virtual-migration-toolkit --timeout=5m
```

For a private registry, create an image-pull secret and link it to the default
service account:

```bash
oc create secret docker-registry registry-credentials +  --docker-server=quay.io +  --docker-username=YOUR_USERNAME +  --docker-password=YOUR_PASSWORD

oc secrets link default registry-credentials --for=pull
```

### Verify the OpenShift deployment

```bash
oc get deployment,pods,service,route +  --selector=app=virtual-migration-toolkit

oc logs deployment/virtual-migration-toolkit --follow
```

The health endpoint is also available through the Route:

```bash
curl --fail "$VMT_ROUTE/_stcore/health"
```

### Update the OpenShift deployment

For an internal OpenShift build:

```bash
oc start-build virtual-migration-toolkit --from-dir=. --follow
oc rollout status deployment/virtual-migration-toolkit --timeout=5m
```

For an external image:

```bash
podman push "$VMT_IMAGE"
oc rollout restart deployment/virtual-migration-toolkit
oc rollout status deployment/virtual-migration-toolkit --timeout=5m
```

### Rotate the application access token

```bash
export VMT_ACCESS_TOKEN="$(openssl rand -base64 32)"

oc create secret generic amt-access +  --from-literal=access-token="$VMT_ACCESS_TOKEN" +  --dry-run=client +  --output=yaml +  | oc apply -f -

oc rollout restart deployment/virtual-migration-toolkit
```

Existing browser sessions must sign in again after the rollout.

### Remove the OpenShift deployment

```bash
oc delete -k openshift/
oc delete buildconfig/virtual-migration-toolkit --ignore-not-found
```

The access-token secret can be removed separately:

```bash
oc delete secret/amt-access --ignore-not-found
```

## Application workflow

1. Upload an RVTools XLSX/CSV export or connect to vCenter.
2. Review the VM and operating-system analysis.
3. Configure worker capacity, overcommit, storage, and HA assumptions.
4. Review the generated OpenShift cluster design and savings estimate.
5. Inspect network, availability, migration risk, and phase recommendations.
6. Download the migration plan or prototype installation configuration.

The sample file `sample_rvtools.csv` can be used for a quick functional test.

## Runtime and security notes

- Maximum upload size is 100 MiB.
- Uploaded data is processed in memory.
- The container runs as a non-root user and supports arbitrary OpenShift UIDs.
- CORS and XSRF protection remain enabled.
- The `amt-access` Secret is required by the OpenShift Deployment.
- For production environments, place the application behind an organization
  identity provider, OpenShift OAuth proxy, or another approved OIDC gateway.
- Do not commit RVTools exports, vCenter credentials, cloud credentials, pull
  secrets, or generated installation scripts containing secrets.

## Troubleshooting

### The pod reports `ImagePullBackOff`

Confirm the image exists and inspect the pod events:

```bash
oc describe pod --selector=app=virtual-migration-toolkit
oc get imagestream virtual-migration-toolkit
```

For external private images, verify the image-pull secret.

### The pod reports a missing `amt-access` Secret

Create the secret before applying or restarting the Deployment:

```bash
oc get secret amt-access
```

Then follow the token-creation instructions above.

### The Route loads but Streamlit disconnects

Confirm that the Route retains the timeout and source-balancing annotations:

```bash
oc describe route virtual-migration-toolkit
```

### The health probe fails

```bash
oc logs deployment/virtual-migration-toolkit
oc port-forward service/virtual-migration-toolkit 8501:8080
curl --fail http://localhost:8501/_stcore/health
```

## Tests

```bash
python -m unittest discover -s tests -v
```

CI uses the same command before building or deploying the application.
