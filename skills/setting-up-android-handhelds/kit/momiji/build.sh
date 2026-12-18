#!/bin/sh
cd "$(dirname "$0")"
docker run --rm --user $(id -u):$(id -g) -e HOME=/w/gradle-home -e GRADLE_USER_HOME=/w/gradle-home -v $PWD:/w:z -w /w/src/android momiji-build ./gradlew --no-daemon assembleFdroidRelease
