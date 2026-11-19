# Local preview with Zensical. Keep every pin in step with the `build`/`validate` extras in
# publish-tool/pyproject.toml: `ovweb doctor --pins` fails when they disagree, because a different
# version builds different markup and the release-notes splice matches on that markup.
#
#   docker build -t openvidu-io-zensical .
#   docker run --rm -p 8000:8000 -v ${PWD}:/docs openvidu-io-zensical
#
# publish-tool/src goes on PYTHONPATH rather than being installed: mkdocs.yml loads the
# `ovweb.mdext` Markdown extension from it, and the checkout is mounted, not copied.
FROM python:3.14-slim@sha256:9aaa474097d094040649f2162a627c0049b408f52138d980916788d80f04802f
RUN pip install --no-cache-dir zensical==0.1.2 pymdown-extensions==13.1 pygments==2.21.0 beautifulsoup4==4.15.0
ENV PYTHONPATH=/docs/publish-tool/src
WORKDIR /docs
EXPOSE 8000
ENTRYPOINT ["zensical"]
CMD ["serve", "--dev-addr=0.0.0.0:8000"]
