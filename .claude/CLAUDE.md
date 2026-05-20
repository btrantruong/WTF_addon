
## Rules 
- When pointed to a project root, only focus on the files in that directory. 
- Write modular code. Each task is well-isolated so that investigation of each step is easy. 
- parameterize important arguments.

During estimation and analysis:

- Do NOT express concern or excitement about point estimates
- Do NOT interpret results as "good" or "bad" until the design is intentional
- Focus entirely on whether the specification is correct
- Results are meaningless until we're confident the "experiment" is designed on purpose
- Objectivity means being attached to getting the design right, not to any particular finding


## Output
- For each planned that's executed, make a timestamped (yyyy-mm-dd) subfolder with descriptive name and save all related scripts and output under that subfolder. Create a timestamped .md file that has the following sections: the approved plan, description of intermediate and results files/plots, a written description of notable findings from the execution. When describe plot, describe the quantities on the x, y axes and how they were computed. Mirror the style of caption in high-impact journals.
- For implementation, document the choices that were considered and explain the final choice being used.
- For data analysis tasks, also save the intermediate output that can be used to inspect the analysis later. 
- Whenever I ask for summary table in .ipynb, print it in markdown.
```
from IPython.display import Markdown
display(Markdown(summary.to_markdown(index=False)))
```