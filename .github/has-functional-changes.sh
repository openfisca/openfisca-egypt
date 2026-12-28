#! /usr/bin/env bash

IGNORE_DIFF_ON="README.md CONTRIBUTING.md Makefile .gitignore .github/*"

last_tagged_commit=`git describe --tags --abbrev=0 --first-parent 2>/dev/null`  # --first-parent: ignore tags reached only through a merged branch

if [[ -z $last_tagged_commit ]]  # No version published yet: every file counts as a functional change.
then
  git ls-files
  echo "No version tag yet: the first version is to be published."
  exit 0
fi

if git diff-index --name-only --exit-code $last_tagged_commit -- . `echo " $IGNORE_DIFF_ON" | sed 's/ / :(exclude)/g'`  # Check if any file that has not be listed in IGNORE_DIFF_ON has changed since the last tag was published.
then
  echo "No functional changes detected."
  exit 1
else echo "The functional files above were changed."
fi
