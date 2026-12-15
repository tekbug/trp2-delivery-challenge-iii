FROM python:3.13-slim-bookworm AS py
FROM copperline/pi-dev:1.8.0
COPY --from=py /usr/local/bin/python3 /usr/local/bin/python3.13 /usr/local/bin/
COPY --from=py /usr/local/lib/libpython3* /usr/local/lib/
COPY --from=py /usr/local/lib/python3.13 /usr/local/lib/python3.13
COPY --from=py /usr/lib/*-linux-gnu/libsqlite3* /usr/lib/*-linux-gnu/libffi* /usr/lib/*-linux-gnu/libexpat* /usr/local/lib/
RUN ldconfig
