CXX      := clang++
CXXFLAGS := -std=c++20 -O3 -mcpu=native -flto -Wall -Wextra -Wpedantic -pthread -DNDEBUG
ASANFLAGS := -std=c++20 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -Wall -Wextra -Wpedantic -pthread
INCLUDES := -Iengine/include
PYTHON   ?= python3

SRCS     := engine/src/main.cpp engine/src/selftest.cpp
HDRS     := $(wildcard engine/include/*.hpp)
LP_HDRS  := engine/lp/lp_core.hpp engine/lp/stream_solvers.hpp

.PHONY: all release asan lp models selftest test bench clean

all: release models

release: build/codebreaker

build/codebreaker: $(SRCS) $(HDRS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) $(INCLUDES) $(SRCS) -o $@

asan: build/codebreaker_asan

build/codebreaker_asan: $(SRCS) $(HDRS)
	@mkdir -p build
	$(CXX) $(ASANFLAGS) $(INCLUDES) $(SRCS) -o $@

lp: build/codebreaker_lp build/codebreaker_lp_s5

build/codebreaker_lp: engine/lp/codebreaker_lp.cpp $(LP_HDRS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) -Iengine/lp engine/lp/codebreaker_lp.cpp -o $@

build/codebreaker_lp_s5: engine/lp/stream5_anomaly.cpp $(LP_HDRS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) -Iengine/lp engine/lp/stream5_anomaly.cpp -o $@

models:
	@if [ ! -f models/en_26.ngm ]; then \
		PYTHONPATH=python $(PYTHON) -m codebreaker.ngram_builder --build-defaults --out-dir models; \
	else \
		echo "models/en_26.ngm already present; skipping starter overwrite (run make clean or ngram_builder directly to rebuild)."; \
	fi

selftest: build/codebreaker build/codebreaker_asan models
	./build/codebreaker selftest --model models/en_26.ngm
	./build/codebreaker_asan selftest --model models/en_26.ngm --moves 25000

test: selftest
	PYTHONPATH=python $(PYTHON) tests/test_stress.py

bench: build/codebreaker models
	PYTHONPATH=python $(PYTHON) tests/bench_throughput.py

clean:
	rm -rf build models/*.ngm
