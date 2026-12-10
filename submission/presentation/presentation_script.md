# Presentation script: slides 12 to 19 (Variant B)

- Deck: `Robotics-Final Presentation_updated.pptx`, slides 12 to 19.
- Length: about 30 seconds per slide, about 4 minutes in total.
- Bold lines are what you say. The `>` line tells you where to point.

---

## Slide 12. Variant B (Nearest Available Cell)

> Point at: the flow chart, then the three gold rows.

**So, we also tried a second version of the idea. We call it Variant B.**
**Here, the server just sends each robot toward the closest spot nobody's visited yet.**
**These gold rows are where it's different from the team version.**
**Everything else in the test is exactly the same.**

## Slide 13. Team Variant vs Variant B: Results

> Point at: the Clustered row.

**Okay, let's jump straight to the results.**
**For random and power-law food, neither version really changes anything.**
**But look at clustered food. They go opposite ways. The team version gets worse, and Variant B gets about 11 percent better.**
**So it's not just the map. It's how you use it.**

## Slide 14. Variant B: Collection Performance

> Point at: the clustered boxes on the right.

**Here's the full picture. Every dot is one run, 50 runs each.**
**Grey is the original CPFA, and blue is Variant B.**
**You can see the blue box only really moves up for clustered food.**

## Slide 15. Variant B: Significance Test

> Point at: the green dot in the red area.

**Now, is that gain real, or just luck?**
**We start by assuming there's no difference, and we only drop that idea if z goes past 1.96.**
**Only clustered food makes it, with z at 2.59 and p at 0.0097.**
**So yes, that gain is real.**

## Slide 16. Variant B: Server Cost at Larger Arenas

> Point at: the flat blue line.

**This one's about how hard the server has to work. Lower is better.**
**Our quadtree stays almost flat, around 133 operations, even when the arena gets way bigger.**
**A grid with the same detail needs over half a million at 80 meters.**
**Just keep in mind, these are synthetic tests, not real robot runs.**

## Slide 17. Why the Clustered Results Differ

> Point at: the long red arrow, then the short green arrow.

**So why the opposite results?**
**The team version sends robots all the way out to empty floor, so they come back with nothing.**
**In Variant B, the robots usually start searching on the way. That happens in 97 out of 100 trips.**
**So the target really just points them in a direction.**

## Slide 18. Comparison with the Grid Paper (GCFA)

> Point at: the colours in the table.

**Quick comparison with the grid paper from the professor's lab.**
**It measures something different, so we're only comparing the direction here.**
**They saw no change on clustered food, while we saw one version get worse and one get better.**

## Slide 19. Limitations & Future Work

> Point at: the two headings.

**Of course, there are some limits. We only tested a 10 meter arena, and we haven't proven the map is what's causing the gain.**
**So next, we want to try bigger arenas, and run the same setup with a random target instead of the map.**
**That's it from me. Thank you!**

---

## Likely questions

| Question | Short answer |
| --- | --- |
| Why is Variant B better only on clustered food? | Honestly, we're not sure yet. Our guess is that half the robots skip the pheromone trails and keep exploring. |
| Were both versions tested the same way? | Yes, same setup. Only the seed numbers are different. |
| What does p = 0.0097 mean? | It means there's less than a 1 in 100 chance of seeing this by luck if there were no real difference. |
| Why don't the robots reach the target? | CPFA checks every 5 seconds whether to start searching, and we kept that rule. |
| What's the difference between CPFA and GCFA? | GCFA is CPFA plus a grid on the server that sends robots to the least-visited areas. |
