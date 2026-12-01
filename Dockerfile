# VirtualMigrationToolkit — Streamlit (VMware → OpenShift Virtualization)
# Podman:  podman build --format docker -t alfs-migration-toolkit:latest .
# Run:     podman run --rm -p 8501:8501 alfs-migration-toolkit:latest
# OpenShift: siehe docs/OPENSHIFT-DEPLOY.md (Projekt vma)

FROM registry.access.redhat.com/ubi10/python-312-minimal:latest AS ubi-python-runtime

USER 0

# Resolve Graphviz with full DNF in a build-only image. The final image uses
# Red Hat's minimal Python runtime and receives only the signed RPM closure.
RUN rpm -qa --qf '%{NAME}\n' | sort -u > /tmp/runtime-packages.txt

FROM registry.access.redhat.com/ubi10/ubi:latest AS graphviz-rpm-builder

USER 0

COPY --from=ubi-python-runtime /tmp/runtime-packages.txt /tmp/runtime-packages.txt

RUN mkdir -p /tmp/graphviz-rpms \
    && { printf 'graphviz\n'; dnf -q repoquery --requires --resolve --recursive --qf '%{name}' graphviz; } \
        | sort -u \
        | grep -Ev '^(coreutils|coreutils-common|fips-provider-next|libcurl)$' \
        > /tmp/graphviz-closure.txt \
    && comm -23 /tmp/graphviz-closure.txt /tmp/runtime-packages.txt > /tmp/graphviz-missing.txt \
    && xargs dnf -q download --destdir=/tmp/graphviz-rpms < /tmp/graphviz-missing.txt

FROM ubi-python-runtime

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HOME=/app \
    STREAMLIT_HOME=/app/.streamlit \
    TMPDIR=/tmp \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_ENABLE_CORS=true \
    STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=true \
    STREAMLIT_SERVER_MAX_UPLOAD_SIZE=100 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Install only the Graphviz runtime closure while preserving RPM metadata for
# accurate Red Hat Quay/Clair vulnerability matching.
COPY --from=graphviz-rpm-builder /tmp/graphviz-rpms /tmp/graphviz-rpms
RUN rpm --checksig /tmp/graphviz-rpms/*.rpm \
    && rpm -Uvh --replacepkgs /tmp/graphviz-rpms/*.rpm \
    && rm -rf /tmp/graphviz-rpms

COPY requirements.txt requirements.lock ./
RUN python -m pip install --no-cache-dir -r requirements.lock

COPY . .

# OpenShift restricted SCC: beliebige UID in Gruppe 0, beschreibbare Pfade
RUN mkdir -p /app/.streamlit /tmp/amt-uploads \
    && chgrp -R 0 /app /tmp \
    && chmod -R g=u /app /tmp

# Kein festes USER: OpenShift setzt arbitrary UID; lokal als non-root starten
USER 1001

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=10s --start-period=25s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=5)" || exit 1

CMD ["streamlit", "run", "app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true", \
     "--server.enableCORS=true", \
     "--server.enableXsrfProtection=true", \
     "--server.maxUploadSize=100", \
     "--browser.gatherUsageStats=false"]
