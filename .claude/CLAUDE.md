
## Rules 
- When pointed to a project root, only focus on the files in that directory. 
- Write modular code. Each task is well-isolated so that investigation of each step is easy. 
- parameterize important arguments.
- When writing output/reports, less is more. Be concise, get to the point. Have clear header, avoid bolding of words. void descriptions in tables unless you are instructed to or absolutely need to.
- Always save timestamped plan that's approved for execution

During estimation and analysis:

- Do NOT express concern or excitement about point estimates
- Do NOT interpret results as "good" or "bad" until the design is intentional
- Focus entirely on whether the specification is correct
- Results are meaningless until we're confident the "experiment" is designed on purpose
- Objectivity means being attached to getting the design right, not to any particular finding


## Output
- For each planned that's executed, make a timestamped (yyyy-mm-dd) subfolder with descriptive name and save all related scripts and output under that subfolder. Create a timestamped .md file that has the following sections: the approved plan, description of intermediate and results files/plots, a written description of notable findings from the execution. When describe plot, describe the quantities on the x, y axes and how they were computed. Mirror the style of caption in high-impact journals.
- Always keep .md files under the root project up-to-date. Whenever the file is updated, always do it with a timestamped and short 1-sentence description
- For implementation, document the choices that were considered and explain the final choice being used.
- For data analysis tasks, also save the intermediate output that can be used to inspect the analysis later. 
- Whenever I ask for summary table in .ipynb, print it in markdown.
```
from IPython.display import Markdown
display(Markdown(summary.to_markdown(index=False)))
```