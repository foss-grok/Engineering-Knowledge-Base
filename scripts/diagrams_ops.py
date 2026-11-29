"""Diagrams for ops pages. See scripts/diagram_core.py."""
from diagram_core import Diagram, sequence, text_w  # noqa: F401

DIAGRAMS = []

CICD = "Docker-Kubernetes/learn/DevOps/devops-cicd-mlops.html"
TRK = "Docker-Kubernetes/learn/DevOps/mlops-tracking-registry-feature-stores.html"


def cicd():
    d = Diagram("cicd-flow", 800, 452, "A CI/CD pipeline from push to production",
                "A developer pushes code. CI runs lint, unit tests, builds the image, scans it and pushes it. If any step fails, "
                "the pipeline stops and the pull request gets a red X. CD updates the deploy repo with the new image tag, Argo CD "
                "syncs the cluster to match git, a canary gets a small share of traffic, then the full rollout happens. "
                "Monitoring and alerts watch the result, and a bad release is rolled back.")
    d.box("push", 16, 16, 212, 46, "Developer pushes code")
    d.group(16, 90, 768, 120, "CI: EVERY PUSH", align="right")
    for i, (bid, t) in enumerate([("lint", "Lint"), ("test", "Unit tests"), ("build", "Build image"), ("scan", "Scan"), ("pimg", "Push image")]):
        d.box(bid, 32 + 148 * i, 122, 120, 46, t, cls="dg-hl" if bid == "pimg" else "dg-box")
        if i:
            d.arrow(prev, bid)
        prev = bid
    d.note(400, 196, "any step fails: the pipeline stops and the PR gets a red X")
    d.group(16, 240, 768, 116, "CD: AFTER MERGE", align="right")
    cd = [("repo", "Update repo", "new image tag"), ("argo", "Argo CD sync", "cluster = git"),
          ("canary", "Canary", "small % of traffic"), ("full", "Full rollout", "everyone")]
    for i, (bid, t, s) in enumerate(cd):
        d.box(bid, 32 + 184 * i, 272, 156, 56, t, s, cls="dg-hl-2" if bid == "full" else "dg-box")
        if i:
            d.arrow(cd[i - 1][0], bid)
    d.box("mon", 560, 384, 224, 56, "Monitoring, alerts", "roll back if errors rise", cls="dg-hl-3")
    d.arrow("push", "lint", "b", "t", offa=-30)
    d.arrow("pimg", "repo", "b", "t", offb=-20)
    d.arrow("full", "mon", "b", "t", offb=-10)
    return d, CICD, "words", ("pre-has", "developer pushes code"), \
        "CI proves the change is safe to ship. CD ships it a little at a time and watches what happens."


def mlops_loop():
    d = Diagram("mlops-loop", 800, 330, "The MLOps loop",
                "Code, versioned data and config feed a tracked training pipeline. It produces a model and its metrics, which go "
                "through a quality gate. A model that passes is registered, for example version 12 moving from staging to production. "
                "It is served on Kubernetes and monitored. Drift or new data triggers retraining, which closes the loop.")
    for i, t in enumerate(["Code", "Data (versioned)", "Config, params"]):
        d.box(f"in{i}", 16, 16 + 58 * i, 170, 46, t)
    d.box("train", 226, 54, 190, 72, "Training pipeline", ["tracked run:", "params, metrics"], cls="dg-hl")
    d.box("model", 456, 62, 150, 56, "Model", "+ metrics")
    d.box("gate", 646, 62, 138, 56, "Quality gate", "good enough?", cls="dg-hl-3")
    d.box("reg", 646, 220, 138, 72, "Registry", ["v12: staging,", "then production"], cls="dg-hl-2")
    d.box("serve", 436, 228, 170, 56, "Serving", "on Kubernetes")
    d.box("mon", 226, 228, 190, 56, "Monitoring", "drift, new data")
    for i, off in enumerate((-20, 0, 20)):
        d.arrow(f"in{i}", "train", offb=off)
    d.arrow("train", "model")
    d.arrow("model", "gate")
    d.arrow("gate", "reg", "b", "t", label="pass")
    d.arrow("reg", "serve", "l", "r", offa=0)
    d.arrow("serve", "mon", "l", "r")
    d.arrow("mon", "train", "t", "b", hl=True, offa=-15, offb=-15, label="retrain")
    return d, CICD, "mlops", ("pre-has", "training pipeline"), \
        "Continuous training: the loop runs again whenever the data drifts or new data arrives."


def mlops_why():
    d = Diagram("mlops-pieces", 800, 300, "Where tracking, the registry and the feature store fit",
                "Code, data and settings feed a training run, which makes a model file. The model goes to the registry and then to "
                "serving. Experiment tracking records the params, metrics and files of each run. The registry records which version "
                "is the champion. The feature store makes sure serving computes the same features that training used.")
    for i, t in enumerate(["Code (git)", "Data", "Settings"]):
        d.box(f"in{i}", 16, 16 + 56 * i, 120, 44, t)
    d.box("run", 176, 56, 130, 64, "Training run", cls="dg-hl")
    d.box("file", 346, 56, 120, 64, "Model file")
    d.box("reg", 506, 56, 120, 64, "Registry", cls="dg-hl")
    d.box("srv", 658, 56, 118, 64, "Serving", cls="dg-hl")
    for i, off in enumerate((-20, 0, 20)):
        d.arrow(f"in{i}", "run", offb=off)
    d.arrow("run", "file"); d.arrow("file", "reg"); d.arrow("reg", "srv")
    d.box("trk", 148, 200, 186, 72, "Experiment tracking", ["params, metrics,", "files per run"], cls="dg-hl-2")
    d.box("alias", 462, 200, 164, 72, "Aliases", ["@champion = v7", "says what to serve"], cls="dg-hl-2")
    d.box("fs", 642, 200, 150, 72, "Feature store", ["same features in", "train and serve"], cls="dg-hl-2")
    d.arrow("run", "trk", "b", "t", offb=0)
    d.arrow("reg", "alias", "b", "t", offa=-22, offb=0)
    d.arrow("fs", "srv", "t", "b")
    return d, TRK, "why", ("pre-has", "training run"), \
        "Tracking remembers how a model was made. The registry says which one to serve. The feature store keeps inputs the same."


def registry():
    d = Diagram("model-registry", 780, 250, "A registered model with versions and aliases",
                "The registered model fraud-detector has three versions. Version 5 is retired. Version 6 has the alias @champion "
                "and production serves it. Version 7 has the alias @challenger and runs in shadow or canary mode. "
                "Each version links back to the training run that made it.")
    d.box("m", 16, 96, 190, 64, "Registered model", "fraud-detector", cls="dg-hl")
    d.box("v5", 280, 16, 210, 56, "Version 5", "from run a81c..., retired", cls="dg-box-2")
    d.box("v6", 280, 100, 210, 56, "Version 6", "from run 3d07...", cls="dg-hl-2")
    d.box("v7", 280, 184, 210, 56, "Version 7", "from run 5fc0...", cls="dg-hl-2")
    d.box("champ", 580, 100, 182, 56, "@champion", "production serves this", cls="dg-hl-3")
    d.box("chal", 580, 184, 182, 56, "@challenger", "shadow or canary")
    d.arrow("m", "v5", offa=-14)
    d.arrow("m", "v6")
    d.arrow("m", "v7", offa=14)
    d.arrow("champ", "v6", "l", "r", label="points to")
    d.arrow("chal", "v7", "l", "r", label="points to")
    return d, TRK, "registry", ("pre-has", "registered model: fraud-detector"), \
        "To promote or roll back, move the alias. Serving loads models:/fraud-detector@champion."


def feature_store():
    d = Diagram("feature-store", 760, 392, "Offline and online feature stores",
                "Feature definitions live as code in git. They fill an offline store, a warehouse or files with the full history "
                "and timestamps, used with point-in-time joins for training. Materialization copies the latest values into an "
                "online store such as Redis or DynamoDB, which the model server reads in milliseconds, for example in about 5 ms "
                "for user_id 7.")
    d.box("defs", 230, 16, 300, 56, "Feature definitions", "code, in git", cls="dg-hl")
    d.box("off", 16, 130, 300, 104, "Offline store", ["warehouse or files", "full history with timestamps", "point-in-time joins"], cls="dg-hl-2")
    d.box("on", 444, 130, 300, 104, "Online store", ["Redis, DynamoDB, ...", "only the latest value per key", "millisecond lookups"], cls="dg-hl-2")
    d.box("train", 16, 300, 300, 56, "Training job", "reads history")
    d.box("srv", 444, 300, 300, 72, "Model server", ["get features for user_id=7", "in about 5 ms"])
    d.arrow("defs", "off", "b", "t", offa=-60)
    d.arrow("defs", "on", "b", "t", offa=60)
    d.arrow("off", "on", label="materialize")
    d.arrow("off", "train", "b", "t")
    d.arrow("on", "srv", "b", "t")
    return d, TRK, "feature-store", ("pre-has", "OFFLINE STORE"), \
        "One definition, two stores: full history for training, the latest value for serving."


def mlops_k8s():
    d = Diagram("mlops-on-k8s", 800, 412, "An MLOps setup on Kubernetes",
                "Inside one cluster: a build-features CronJob writes the offline store. A materialize CronJob copies the latest values "
                "into the online store. A train Job logs to the MLflow tracking server, which keeps metadata in PostgreSQL and files "
                "in object storage. A CI gate sets the @champion alias. The model-server Deployment loads the champion model and reads "
                "features from the online store. A skew-check CronJob recomputes features offline and alerts on differences.")
    d.group(16, 16, 768, 380, "KUBERNETES CLUSTER")
    W = 168
    X = [36, 226, 416, 606]
    d.box("bf", X[0], 56, W, 56, "build-features", "CronJob")
    d.box("mat", X[1], 56, W, 56, "materialize", "CronJob")
    d.box("train", X[2], 56, W, 56, "train", "Job, GPU or CPU")
    d.box("ci", X[3], 170, W, 72, "CI gate", ["sets @champion", "= version N"], cls="dg-hl-3")
    d.box("off", X[0], 170, W, 72, "Offline store", ["warehouse or", "object storage"], cls="dg-hl-2")
    d.box("on", X[1], 170, W, 72, "Online store", ["Redis or", "managed"], cls="dg-hl-2")
    d.box("ml", X[2], 170, W, 72, "MLflow server", ["tracking +", "registry"], cls="dg-hl")
    d.box("skew", X[0], 304, W, 72, "skew-check", ["CronJob: compare,", "then alert"])
    d.box("ms", X[1], 304, W, 72, "model-server", ["Deployment,", "loads @champion"], cls="dg-hl")
    d.box("st", X[3], 304, W, 72, "MLflow storage", ["PostgreSQL +", "S3 or GCS"])
    d.arrow("bf", "off", "b", "t")
    d.arrow("mat", "on", "b", "t")
    d.arrow("off", "on")
    d.arrow("train", "ml", "b", "t")
    d.arrow("ci", "ml", "l", "r")
    d.arrow("on", "ms", "b", "t", label="features")
    d.arrow("ml", "ms", "b", "r", offa=-40, label="model")
    d.arrow("ml", "st", "b", "t", offa=40)
    d.arrow("off", "skew", "b", "t", label="recompute")
    return d, TRK, "kubernetes", ("pre-has", "Kubernetes cluster"), \
        "Batch work runs as Jobs and CronJobs. Only the model server must be up all the time."


DIAGRAMS = [cicd, mlops_loop, mlops_why, registry, feature_store, mlops_k8s]
