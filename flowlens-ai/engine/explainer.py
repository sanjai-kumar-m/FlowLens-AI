import traceback

def explain(cpu, memory, disk):
    try:
        # Validate inputs
        if not all(isinstance(x, (int, float)) for x in [cpu, memory, disk]):
            raise ValueError("CPU, memory, and disk must be numeric values")
        
        # Determine specific problem
        problems = []
        causes = []
        actions = []
        
        if cpu > 85:
            problems.append(f"Very high CPU usage ({cpu}%)")
            causes.append("CPU-intensive processes or runaway applications")
            actions.append("Close CPU-heavy applications or check for malware")
        elif cpu > 70:
            problems.append(f"Elevated CPU usage ({cpu}%)")
            causes.append("Multiple applications running simultaneously")
            actions.append("Consider closing unnecessary applications")
        
        if memory > 85:
            problems.append(f"Critical memory usage ({memory}%)")
            causes.append("Memory leak or too many background processes")
            actions.append("Close memory-heavy apps (browsers, IDEs) or restart system")
        elif memory > 70:
            problems.append(f"High memory usage ({memory}%)")
            causes.append("Many applications consuming RAM")
            actions.append("Close unused applications to free up memory")
        
        if disk > 90:
            problems.append(f"Critical disk usage ({disk}%)")
            causes.append("Disk nearly full, system may become unstable")
            actions.append("Delete unnecessary files or expand storage immediately")
        elif disk > 80:
            problems.append(f"High disk usage ({disk}%)")
            causes.append("Low disk space remaining")
            actions.append("Clean up temporary files and unused programs")
        
        # Default message if no specific thresholds met
        if not problems:
            problems.append("System load is abnormal")
            causes.append("Too many background processes or heavy apps")
            actions.append("Close heavy apps or restart system")
        
        problem_text = "\n".join(f"• {p}" for p in problems)
        cause_text = "\n".join(f"• {c}" for c in causes)
        action_text = "\n".join(f"• {a}" for a in actions)
        
        return f"""
⚠️ FlowLens AI Alert

Current Metrics:
CPU: {cpu}%
Memory: {memory}%
Disk: {disk}%

Problems Detected:
{problem_text}

Likely Causes:
{cause_text}

Impact:
Slow system performance / potential crash risk

Recommended Actions:
{action_text}
"""
    except ValueError as e:
        print(f"❌ Validation error in explainer: {str(e)}")
        return f"⚠️ FlowLens AI Alert\n\nError: Invalid input data - {str(e)}"
    except Exception as e:
        print(f"❌ Error generating explanation: {type(e).__name__} - {str(e)}")
        traceback.print_exc()
        return f"⚠️ FlowLens AI Alert\n\nError: Could not generate detailed explanation - {str(e)}"