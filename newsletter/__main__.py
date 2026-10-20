"""Enable ``python -m newsletter`` to run the pipeline."""

from newsletter.graph import main
import asyncio

if __name__ == "__main__":
    asyncio.run(main())