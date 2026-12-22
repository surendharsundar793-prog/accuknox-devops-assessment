#!/bin/bash

REPO="surendharsundar793-prog/accuknox-devops-assessment"
IMAGE="surendharr/wisecow"
DEPLOYMENT="wisecow-deployment"

echo "Starting Wisecow Continuous Deployment..."

while true
do
    echo "Checking for successful builds..."

    SHA=$(gh run list \
        --repo "$REPO" \
        --workflow ci-cd.yml \
        --branch main \
        --event push \
        --limit 1 \
        --json headSha,conclusion \
        --jq '.[0] | select(.conclusion == "success") | .headSha')

    if [[ "$SHA" =~ ^[0-9a-f]{40}$ ]]; then

        CURRENT=$(kubectl --context wisecow get deployment \
            "$DEPLOYMENT" \
            -o jsonpath='{.spec.template.spec.containers[0].image}')

        if [ -n "$CURRENT" ] && [ "$CURRENT" != "$IMAGE:$SHA" ]; then

            echo "New image detected: $IMAGE:$SHA"

            if kubectl --context wisecow set image \
                deployment/"$DEPLOYMENT" \
                wisecow="$IMAGE:$SHA" &&
               kubectl --context wisecow rollout status \
                deployment/"$DEPLOYMENT" --timeout=180s
            then
                echo "Deployment successful!"
            else
                echo "Deployment failed. Check pod status."
            fi

        else
            echo "No new deployment required or cluster unavailable."
        fi
    else
        echo "Waiting for a successful build..."
    fi

    sleep 30
done
