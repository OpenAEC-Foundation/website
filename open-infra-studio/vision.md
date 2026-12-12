# Our vision for Open Infra Studio

[Nederlands](vision.nl.md)

**We want to build the world’s best civil engineering design software. In every respect.**

That means excellence in civil engineering, technical quality, ease of use, reliability, speed, flexibility and the ability to adapt over time. That ambition applies to the entire application, including the parts we haven’t thought of yet.

The quality of the architecture behind the software matters just as much as the quality people experience when they use it. What we build today should still save us time and money five, ten and twenty years from now.

## 1. One fully integrated application

Every part of Open Infra Studio must work with the others.

- GIS and data sources
- Surveying and point clouds
- Terrain models and earthworks
- Roads, railways and junctions
- Sewers, cables and pipelines
- Hydrology and water management
- Geotechnical engineering and the subsurface
- Planting and street furniture
- Materials and object libraries
- Quantities and cost estimates
- Drawings and deliverables
- Automation and AI
- Every future capability

Once information is available anywhere in the application, people should be able to use it wherever it matters. They should rarely have to enter it again, convert it or copy it.

Designers must be able to work on the same project at every scale, from the model of the entire area down to the smallest structural detail. They must be able to develop road and tunnel cross sections, precast concrete elements and steel structures in full detail, including reinforcement, connections and fabrication drawings. They can do this in Open Infra Studio or in specialist software. In either case, it must be clear where each component belongs, which version was used and what a change affects.

## 2. Designed for worldwide use from the start

People in the Netherlands, the United States, France and Kazakhstan should be able to do the same kinds of work in the same application.

Available data, local regulations and project agreements determine what is possible. The architecture should impose as few additional limits as possible.

These principles apply everywhere.

- The interface stays familiar across countries.
- People choose their language independently of the country they design for.
- Each project keeps its own location.
- Different coordinate systems, vertical datums and units get full support.
- We can add local drawing standards, regulations and workflows without rebuilding the rest of the application.

Supporting a new country should largely come down to making the right data and local conventions available.

## 3. Adding a data source must be exceptionally easy

Our ultimate goal is to integrate every useful public data source in the world.

Our team should be able to add a source of a familiar kind by filling in its properties, describing what the data means and checking the result.

The source should then work automatically with every relevant feature of Open Infra Studio.

**Adding the hundredth source of a given kind should be as easy as adding the tenth, preferably easier.**

When we need a genuinely new technique, we’ll build one reusable solution that future sources and features can benefit from.

## 4. Exceptional software architecture

This is one of our most important requirements. We’re prepared to invest substantial time in it.

| Quality | What we mean |
|---|---|
| **Adaptable over time** | Uses we can’t foresee today should find a natural place in the application later. |
| **Flexible** | We can change components, techniques and workflows without rebuilding large parts of the application. |
| **General** | When the same problem comes up in several places, we solve it well once. |
| **Modular** | Each component has a clear responsibility and can be improved or replaced independently. |
| **Elegant** | The solution is logical, easy to follow and as simple as possible, even when the subject is complex. |
| **Extensible** | New features can build on what already exists. |
| **Maintainable** | A future developer can understand how the parts fit together and where a change belongs. |
| **Scalable** | The architecture works for a small drawing and a vast infrastructure project alike. |
| **Reliable** | Data stays accurate, traceable and recoverable, even when something goes wrong. |
| **Efficient** | The application avoids repeating work and uses processing power and memory wisely. |

We also want to keep our enthusiasm from making the system more complicated than necessary. When two solutions offer the same capabilities and quality, we prefer the simpler one.

## 5. Extensibility has to work both ways

This may be the most important practical test of the entire architecture.

**A new data source must work immediately with existing features. A new feature must work immediately with existing data sources and projects.**

Imagine that five years from now we build a new tool to calculate the environmental impact of a design.

It should be able to use all the relevant information we already have about materials, quantities, earthworks, transport, design alternatives and existing assets.

We shouldn’t have to build a separate connection to every source, country and existing part of the application.

A new feature may need additional information. When it does, we ask only for what’s actually missing.

## 6. The best user experience in the industry

A new user should quickly understand how the software works. An experienced civil designer should be able to work with exceptional efficiency.

Civil 3D is our main point of reference. Ultimately, every Civil 3D user should be able to switch without losing any functionality.

At the same time, we want to examine every established way of working critically.

- Can we eliminate steps?
- Can we prevent mistakes?
- Can we make information available automatically?
- Can we make complex tasks easier to understand?
- Can we help people achieve a better result faster?
- Can we give people more freedom and control?

Familiar professional terms, commands and controls have a place here. Where existing software makes work cumbersome, we’re free to rethink the process from the ground up.

## 7. People stay in control of their projects

The application should offer as much help and automation as possible while making it clear what’s happening.

People need to be able to tell the following apart.

- The original source data.
- Existing conditions as surveyed or corrected.
- Different design alternatives.
- Earlier versions of a design.
- Drawings and files formally issued to others.
- What was actually built.

When new data arrives, people must be able to see in advance how it would affect their designs, calculations, quantities and drawings. They decide what to update and can restore earlier choices.

An automated process must never silently undo someone’s work.

## 8. Professional accuracy and reliability

People must be able to trust the results.

A missing elevation must never silently turn into a measured one. A pipe from another country must never disappear from a cross section because its layer has a different name. An object shown on five sheets must never end up on the order five times.

We must always be able to trace important data and calculations back to their sources, see which assumptions were made and identify any remaining uncertainty.

That applies all the way from bringing data into the project to handing it over.

## 9. Speed and scale

Our goal is for the application to remain responsive and pleasant to use on projects with hundreds of thousands of objects and large volumes of geographic data.

First we build a complete, correct solution. Then we measure where the bottlenecks are and focus our improvements there.

We account for that future scale in the architecture from the start so that today’s choices leave room to grow.

Development itself needs to stay efficient too. Ideally, the automated checks for a routine change should finish in under ten minutes. More extensive checks can run separately.

## 10. No half measures

We’re willing to rethink existing components or rewrite them entirely when that demonstrably gives us a better foundation.

The fact that an approach is already in place is no reason on its own to keep it.

We want to solve problems at their source. Every temporary exception we introduce today can cost us time and money again in the future.

People must be able to keep working throughout the transition. We must preserve compatibility with Open CAD Studio, existing drawings and current functionality, and keep regular releases going.

---

## The ultimate test

This is our charge to everyone who works on Open Infra Studio, now and in the future.

> **Build the world’s best civil engineering design software, with an architecture as ambitious as the product itself.**
>
> Make every part work with the others. Make the application usable worldwide and make it as easy as possible to integrate new data, techniques and capabilities.
>
> Design each solution with today’s users, tomorrow’s developers and the possibilities we’ll want to add in ten years in mind.
>
> Invest in fundamental quality now when it will save us time and money and give us more freedom later. Be willing to reconsider past decisions. Choose simplicity wherever possible and be thorough wherever necessary.
>
> **Every addition must make the whole application stronger and lay a better foundation for future improvements.**
