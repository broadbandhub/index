# Contributing

The change this repository takes is one line in `apps.yaml`: adding an
app, removing one, or following a repository that was renamed.

```bash
pip install pyyaml
python3 check.py
```

That is what CI runs. Set `GITHUB_TOKEN` if GitHub's unauthenticated
limit of 60 requests an hour gets in the way.

To change what a listing shows, publish a release of the app. To change
how the catalogue reads a release, or the format of `app.yaml`, open an
issue on the
[app template](https://github.com/cpecontainers/app-template).

Pull requests are squash-merged, so the title becomes the commit
subject: `type(area): summary`, for example `feat(apps): list probe`.
