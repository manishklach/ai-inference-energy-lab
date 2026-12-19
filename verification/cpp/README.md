# Audit a synthetic window in C++17

The [native reader](verify.cpp) implements [ev-open/1](../SPEC.md). It accepts one envelope and an external pin. It does not call Python, load the answer key or use the benchmark scorer. Python is needed only for the optional comparison harness.

## Build and run

From the checkout root use a C++17 compiler, nlohmann/json headers and OpenSSL libcrypto development files. On Ubuntu the development packages are nlohmann-json3-dev and libssl-dev. Use an existing include directory with -I if the headers are installed locally. Choose a new scratch directory outside the tracked source.

~~~sh
out=$(mktemp -d)
g++ -std=c++17 -Wall -Wextra -Werror -pedantic verification/cpp/verify.cpp -lcrypto -o "$out/ev-open"
"$out/ev-open" verification/cases/boundary.json --pin 08cb4c6d80594f25ba3792edfba34cf7a3dae639c779870baab57d634ee042e4
~~~

One answer meets both deadlines exactly. The report gives service PASS, 1,000 mJ, one qualified answer and jqa [1,1]. The single observation leaves comparison UNASSESSED. For new records obtain the expected SHA-256 separately. Never select a pin by hashing an untrusted submission.

Exit 0 includes valid evidence of failed service. Exit 1 rejects the submission with a JSON reason. Exit 2 covers bad arguments, file errors, size above 1 MiB and operational errors. The reader also caps parser nesting at 32, well beyond all defined fields. The exchange label reference/1 follows the [kit convention](../README.md#implement-a-compatible-reader). Record the native source revision and compiler separately.

## Compare complete decisions

Use Python 3.10+ with no third-party Python modules. Supply a fresh output path.

~~~sh
python3 -I verification/cpp/compare.py "$out/ev-open" "$out/reports.json"
python3 -I verification/conformance.py --check "$out/reports.json"
~~~

Expected output

~~~text
PASS 21 pinned reports vs manifest and Python
PASS 90 additional input checks
PASS 21 ev-open/1 cases
~~~

[compare.py](compare.py) runs the executable as a subprocess, compares exit status and every output field with [Python](../reference.py), and checks the 21 pinned results against [the unchanged manifest](../expected.json). JSON key order and whitespace are immaterial. Types, fractions, nulls, identity, reason codes and array order must match. Only native reports for the published cases enter the exchange file.

The additional checks cover 14 malformed or out-of-domain inputs, 54 combinations of first-token time, completion, correctness and meter availability or value, four contract changes, fourteen paired and pooled controls, a 32-billion-mJ sum, 1,024 reverse-ordered IDs and two file-size boundaries. The oversized case checks rejection before parsing. Fresh pins for generated inputs deliberately isolate semantic checks from byte integrity.

## Local result and limits

On Ubuntu 24.04 under WSL, GCC 13.3, nlohmann/json 3.11.3, OpenSSL 3.0.13 and Python 3.12.3, both ordinary and instrumented builds produced the output above. To reproduce the instrumented build add `-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie` to the compiler command and repeat with new output paths.

This is a separate implementation developed with access to the reference and specification. The original manifest was generated from the Python implementation. Agreement can expose implementation drift but shared interpretation errors remain possible. No independent third-party review, hardware measurement, speed comparison or proof of source equivalence is implied. The [mathematical model](../MODEL.md) covers selected accounting rules.
