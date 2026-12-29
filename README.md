<p align="center">
  <img src="favicon/web-app-manifest-512x512.png" alt="SPaRC Logo" width="128"/>
</p>

# SPaRC Website

**SPaRC: A Spatial Pathfinding Reasoning Challenge**

A web-based visualization and puzzle annotation tool for SPaRC spatial reasoning puzzles.

## Overview

This repository hosts the code for the SPaRC dataset website. SPaRC contains 1,000 grid puzzles that challenge spatial reasoning abilities. For detailed information, visit [sparc.gipplab.org](https://sparc.gipplab.org).

## Features

- Interactive puzzle annotator
- Puzzle visualization tools
- Automatic solvers

## Update the leaderboard and pages

The pages `/leaderboard/`, `/spatial-reasoning-test/`, `/llm-benchmarks/` and `/spatial-reasoning-benchmarks/`, the first table on the homepage and `sitemap.xml` are built by a script. Change `leaderboard/results.json` or the texts in `_src/`, then run:

```bash
python3 _src/build.py
node _src/check_test.js   # checks the puzzles of the test page
```

## Links

- **Website**: [sparc.gipplab.org](https://sparc.gipplab.org)
- **Dataset**: [HuggingFace/lkaesberg/SPaRC](https://huggingface.co/datasets/lkaesberg/SPaRC)
- **Original Repo**: [jbzdarkid/jbzdarkid.github.io](https://github.com/jbzdarkid/jbzdarkid.github.io)

## Credits

- The SPaRC website is a fork of [jbzdarkid's repository](https://github.com/jbzdarkid/jbzdarkid.github.io) 

## Contact

For questions: l.kaesberg@uni-goettingen.de

## License

- **Code**: BSD 3-Clause
- **Dataset**: CC-BY-SA-4.0 · © 2025 SPaRC Authors 
