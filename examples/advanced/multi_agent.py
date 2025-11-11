"""
Multi-Agent System Example

Demonstrates:
- Parallel agent execution
- Agent collaboration
- Result synthesis
- Complex workflows
"""

import asyncio
from promptmesh import GraphBuilder, Graph
from promptmesh.adapters.llm.mock import MockLLMAdapter


async def main():
    print("=" * 70)
    print("Multi-Agent Research System Example")
    print("=" * 70)
    
    # Build multi-agent graph
    graph_model = (
        GraphBuilder("research_team")
        .set_metadata(
            description="Multi-agent research system",
            tags=["agents", "research", "collaboration"]
        )
        # Coordinator
        .add_llm_node(
            "coordinator",
            prompt="Break down research query: {{query}}",
            model="gpt-4",
            temperature=0.3
        )
        # Specialist agents (parallel)
        .add_llm_node(
            "web_researcher",
            prompt="Search web for: {{topic}}",
            model="gpt-4",
            system_prompt="You are a web research specialist."
        )
        .add_llm_node(
            "academic_researcher",
            prompt="Search academic papers for: {{topic}}",
            model="gpt-4",
            system_prompt="You are an academic research specialist."
        )
        .add_llm_node(
            "code_researcher",
            prompt="Search code repositories for: {{topic}}",
            model="gpt-4",
            system_prompt="You are a code analysis specialist."
        )
        # Synthesizer
        .add_llm_node(
            "synthesizer",
            prompt="""Synthesize findings from all agents:

Web Research: {{web_researcher}}
Academic Research: {{academic_researcher}}
Code Research: {{code_researcher}}

Create comprehensive summary:""",
            model="gpt-4",
            temperature=0.7,
            system_prompt="You are a research synthesis expert."
        )
        # Edges - parallel execution
        .add_edge("coordinator", "web_researcher")
        .add_edge("coordinator", "academic_researcher")
        .add_edge("coordinator", "code_researcher")
        # Convergence
        .add_edge("web_researcher", "synthesizer")
        .add_edge("academic_researcher", "synthesizer")
        .add_edge("code_researcher", "synthesizer")
        # Entry and exit
        .set_entry("coordinator")
        .set_exit("synthesizer")
        .build()
    )
    
    print(f"\nGraph: {graph_model.name}")
    print(f"Total Nodes: {len(graph_model.nodes)}")
    print(f"Agents: {len([n for n in graph_model.nodes if 'researcher' in n.id])}")
    
    # Visualize agent structure
    print("\n" + "-" * 70)
    print("Agent Architecture:")
    print("-" * 70)
    print("""
    Coordinator
         ├─→ Web Researcher
         ├─→ Academic Researcher
         └─→ Code Researcher
              ↓
         Synthesizer
    """)
    
    # Mock adapters
    adapters = {
        "llm": MockLLMAdapter(responses={
            "coordinator": "Research topics: AI safety principles, alignment frameworks, governance models",
            "web_researcher": """Web findings:
- Recent AI safety frameworks emphasize transparency and accountability
- Industry leaders propose regulatory sandboxes
- Public discourse focuses on responsible development""",
            "academic_researcher": """Academic findings:
- Papers on AI alignment show progress in RLHF techniques
- Constitutional AI provides promising direction
- Multi-stakeholder governance models emerging""",
            "code_researcher": """Code findings:
- Safety implementations in open-source LLM frameworks
- Monitoring and evaluation toolkits
- Red-teaming utilities for adversarial testing""",
            "synthesizer": """Comprehensive Research Summary: AI Safety

Key Findings:
1. Technical Approaches: Reinforcement Learning from Human Feedback (RLHF) and Constitutional AI show promise in creating aligned systems.

2. Governance: Multi-stakeholder frameworks combining industry self-regulation with government oversight are emerging as viable models.

3. Practical Implementation: Open-source toolkits for monitoring, evaluation, and red-teaming enable widespread adoption of safety practices.

4. Current Trends: Industry moves toward transparency, academia advances alignment theory, and practitioners build safety infrastructure.

Conclusion: AI safety encompasses technical, governance, and implementation dimensions, with active progress across all fronts."""
        })
    }
    
    # Execute
    print("\n" + "-" * 70)
    print("Executing Multi-Agent Research")
    print("-" * 70)
    
    print("\n🔄 Coordinator distributing research tasks...")
    result = await Graph.from_model(graph_model).run(
        inputs={"query": "AI Safety"},
        adapters=adapters
    )
    
    print("✅ Coordinator: Task distribution complete\n")
    
    print("🔍 Agent Findings:")
    print("\n📰 Web Researcher:")
    print(f"   {result['web_researcher'][:80]}...")
    
    print("\n🎓 Academic Researcher:")
    print(f"   {result['academic_researcher'][:80]}...")
    
    print("\n💻 Code Researcher:")
    print(f"   {result['code_researcher'][:80]}...")
    
    print("\n🔗 Synthesizer combining all findings...")
    print("-" * 70)
    print("\n📊 Final Synthesis:")
    print(result['synthesizer'])
    print("-" * 70)
    
    print("\n" + "=" * 70)
    print("💡 Multi-Agent Benefits:")
    print("   ✓ Parallel processing for speed")
    print("   ✓ Specialized agents for depth")
    print("   ✓ Synthesis for comprehensive insights")
    print("   ✓ Scalable to many agents")
    print("\n🔧 Production Tips:")
    print("   - Use different models for different agents")
    print("   - Implement agent memory/state")
    print("   - Add error handling per agent")
    print("   - Monitor individual agent performance")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
