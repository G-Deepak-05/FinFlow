# syntax=docker/dockerfile:1

# ---- Build stage (none needed for static Traefik) ----
FROM traefik:v3.0 AS runtime

# Set a non‑root user for security
USER traefik

# Copy configuration files
COPY dynamic.yaml /etc/traefik/dynamic.yaml
COPY traefik.yaml /etc/traefik/traefik.yaml

# Expose standard ports
EXPOSE 80 443

# Entrypoint is the default Traefik binary
ENTRYPOINT ["traefik"]
CMD ["--configFile=/etc/traefik/traefik.yaml"]
