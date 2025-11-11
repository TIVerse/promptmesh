"""
Advanced Conditional Routing Example

Demonstrates:
- Multiple conditional edges
- Priority-based routing
- DSL condition evaluation
- Complex decision trees
"""

import asyncio
from promptmesh import GraphBuilder, Graph
from promptmesh.adapters.llm.mock import MockLLMAdapter


async def main():
    print("=" * 70)
    print("Advanced Conditional Routing Example")
    print("=" * 70)
    
    # Build multi-path graph
    graph_model = (
        GraphBuilder("smart_router")
        .set_metadata(
            description="Intelligent request router with fallbacks",
            version="1.0.0"
        )
        # Classifier node
        .add_llm_node(
            "intent_classifier",
            prompt="Classify the intent: {{user_input}}",
            model="gpt-4",
            temperature=0.1
        )
        # Confidence checker
        .add_transform_node(
            "confidence_check",
            description="Check classification confidence"
        )
        # Handler nodes
        .add_llm_node(
            "technical_handler",
            prompt="Technical response: {{user_input}}",
            model="gpt-4"
        )
        .add_llm_node(
            "sales_handler",
            prompt="Sales response: {{user_input}}",
            model="gpt-3.5-turbo"
        )
        .add_llm_node(
            "general_handler",
            prompt="General response: {{user_input}}",
            model="gpt-3.5-turbo"
        )
        .add_llm_node(
            "clarification_handler",
            prompt="Ask clarifying question: {{user_input}}",
            model="gpt-3.5-turbo"
        )
        # Primary routing from classifier
        .add_conditional_edge(
            "intent_classifier",
            "confidence_check",
            condition="output.confidence > 0.7",
            priority=10
        )
        .add_conditional_edge(
            "intent_classifier",
            "clarification_handler",
            condition="output.confidence <= 0.7",
            priority=5
        )
        # Secondary routing from confidence check
        .add_conditional_edge(
            "confidence_check",
            "technical_handler",
            condition="output.intent == 'technical'",
            priority=10
        )
        .add_conditional_edge(
            "confidence_check",
            "sales_handler",
            condition="output.intent == 'sales'",
            priority=10
        )
        .add_conditional_edge(
            "confidence_check",
            "general_handler",
            condition="output.intent == 'general'",
            priority=5
        )
        # Entry and exit
        .set_entry("intent_classifier")
        .set_exits([
            "technical_handler",
            "sales_handler",
            "general_handler",
            "clarification_handler"
        ])
        .build()
    )
    
    print(f"\nGraph: {graph_model.name}")
    print(f"Nodes: {len(graph_model.nodes)}")
    print(f"Edges: {len(graph_model.edges)}")
    print(f"Conditional edges: {sum(1 for e in graph_model.edges if e.condition)}")
    
    # Test scenarios
    scenarios = [
        {
            "name": "High Confidence Technical",
            "input": "How do I configure the API?",
            "classifier_response": {"intent": "technical", "confidence": 0.95},
            "confidence_check_response": {"intent": "technical"},
            "expected_handler": "technical_handler"
        },
        {
            "name": "High Confidence Sales",
            "input": "What are your pricing plans?",
            "classifier_response": {"intent": "sales", "confidence": 0.92},
            "confidence_check_response": {"intent": "sales"},
            "expected_handler": "sales_handler"
        },
        {
            "name": "Low Confidence",
            "input": "Something weird happened",
            "classifier_response": {"intent": "unknown", "confidence": 0.45},
            "confidence_check_response": None,
            "expected_handler": "clarification_handler"
        }
    ]
    
    print("\n" + "-" * 70)
    print("Testing Scenarios")
    print("-" * 70)
    
    for scenario in scenarios:
        print(f"\n📋 {scenario['name']}:")
        print(f"   Input: {scenario['input']}")
        
        # Setup adapters for this scenario
        adapters = {
            "llm": MockLLMAdapter(responses={
                "intent_classifier": scenario["classifier_response"],
                "technical_handler": "Here's how to configure the API...",
                "sales_handler": "Our pricing plans are...",
                "general_handler": "I can help you with that...",
                "clarification_handler": "Could you provide more details?"
            }),
            "transform": MockLLMAdapter(responses={
                "confidence_check": scenario.get("confidence_check_response", {})
            })
        }
        
        result = await Graph.from_model(graph_model).run(
            inputs={"user_input": scenario["input"]},
            adapters=adapters
        )
        
        # Find which handler was used
        executed_handler = None
        for handler in ["technical_handler", "sales_handler", "general_handler", "clarification_handler"]:
            if handler in result:
                executed_handler = handler
                break
        
        print(f"   ✅ Routed to: {executed_handler}")
        print(f"   Response: {result.get(executed_handler, 'N/A')}")
    
    print("\n" + "=" * 70)
    print("💡 Key Takeaways:")
    print("   - Conditional routing enables intelligent workflows")
    print("   - Priority ordering controls evaluation sequence")
    print("   - DSL conditions provide safe, flexible logic")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
