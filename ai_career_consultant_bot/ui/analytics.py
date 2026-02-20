"""
Analytics Dashboard
Visualizations and metrics for usage tracking
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
from datetime import datetime
from typing import Dict


def render_analytics_dashboard():
    """
    Full analytics dashboard with dark theme.
    
    Displays:
    - Session metrics (messages, tools, tokens, cost)
    - Tool usage breakdown (bar chart)
    - Conversation flow (message length over time)
    - Cost per interaction (line chart)
    - RAG query translations (data table)
    - Export options (JSON, TXT, PDF)
    """
    
    st.markdown("""
<div style="
    background:
        radial-gradient(circle at top left, rgba(99,102,241,0.35), transparent 60%),
        linear-gradient(135deg, #1e1b4b, #312e81);
    padding: 1.5rem 2rem;
    border-radius: 24px;
    color: white;
    margin-bottom: 1.5rem;
    box-shadow: 0 20px 60px rgba(0,0,0,0.2);
">
  <h2 style="margin:0; font-family:'Syne',sans-serif; font-size:1.6rem;">📊 Analytics Dashboard</h2>
  <p style="opacity:0.85; margin:0.3rem 0 0; font-size:0.9rem;">Track usage, costs, tool calls, and RAG query performance</p>
</div>
""", unsafe_allow_html=True)

    msgs      = st.session_state.get("messages", [])
    tool_log  = st.session_state.get("tool_log", [])
    cost_log  = st.session_state.get("cost_log", [])
    query_log = st.session_state.get("query_log", [])

    if not msgs:
        st.markdown("""
<div style="background:white; padding:3rem; border-radius:20px; text-align:center; color:#64748b;">
  <div style="font-size:2.5rem; margin-bottom:0.75rem;">💬</div>
  <p style="font-size:1rem; margin:0;">Start chatting to see analytics!</p>
</div>
""", unsafe_allow_html=True)
        return

    # Calculate metrics
    total_msgs   = len(msgs)
    total_tools  = len(tool_log)
    total_cost   = sum(c.get("cost", 0) for c in cost_log)
    total_tokens = sum(c.get("tokens", 0) for c in cost_log)

    # Top metric cards
    _render_metric_cards(total_msgs, total_tools, total_tokens, total_cost)
    
    st.markdown("<br>", unsafe_allow_html=True)

    # Charts
    col_left, col_right = st.columns(2)
    
    with col_left:
        _render_tool_usage_chart(tool_log)
    
    with col_right:
        _render_conversation_flow_chart(msgs)
    
    # Cost per interaction
    _render_cost_chart(cost_log, total_cost, total_tokens)
    
    # Query translations table
    if query_log:
        _render_query_log_table(query_log)
    
    # Export options
    _render_export_buttons(msgs, tool_log, cost_log, query_log, 
                           total_msgs, total_tools, total_tokens, total_cost)


def _render_metric_cards(total_msgs, total_tools, total_tokens, total_cost):
    """Render top metric cards."""
    c1, c2, c3, c4 = st.columns(4)
    card_style = """
        background: linear-gradient(135deg, #4f46e5, #7c3aed);
        border-radius: 20px; padding: 1.6rem 1rem; text-align: center;
        box-shadow: 0 10px 30px rgba(99,102,241,0.35);
        margin: 0.2rem 0; transition: all 0.2s ease;
    """
    val_style = "font-family:'Syne',sans-serif; font-size:2rem; font-weight:800; color:white; line-height:1;"
    lbl_style = "font-size:0.72rem; color:rgba(255,255,255,0.8); margin-top:0.4rem; text-transform:uppercase; letter-spacing:0.08em;"

    with c1:
        st.markdown(f'''<div style="{card_style}">
  <div style="{val_style}">{total_msgs}</div>
  <div style="{lbl_style}">💬 Total Messages</div>
</div>''', unsafe_allow_html=True)
    with c2:
        st.markdown(f'''<div style="{card_style}">
  <div style="{val_style}">{total_tools}</div>
  <div style="{lbl_style}">🛠️ Tool Calls</div>
</div>''', unsafe_allow_html=True)
    with c3:
        st.markdown(f'''<div style="{card_style}">
  <div style="{val_style}">{total_tokens:,}</div>
  <div style="{lbl_style}">🔢 Est. Tokens</div>
</div>''', unsafe_allow_html=True)
    with c4:
        st.markdown(f'''<div style="{card_style}">
  <div style="{val_style}">${total_cost:.4f}</div>
  <div style="{lbl_style}">💰 Est. Cost (USD)</div>
</div>''', unsafe_allow_html=True)


def _render_tool_usage_chart(tool_log):
    """Render tool usage breakdown chart."""
    st.markdown("""
<div style="background:#1a1f2e; padding:1.5rem; border-radius:16px; border:1px solid #2d3548; margin-bottom:1.5rem; box-shadow:0 4px 12px rgba(0,0,0,0.15);">
  <h3 style="margin:0 0 1rem 0; font-family:'DM Sans',sans-serif; font-weight:600; font-size:0.95rem; color:#94a3b8;">🛠️ Tool Usage Breakdown</h3>
""", unsafe_allow_html=True)

    if tool_log:
        tool_counts: Dict[str, int] = {}
        for t in tool_log:
            tool_counts[t] = tool_counts.get(t, 0) + 1

        df_tools = pd.DataFrame({
            "Tool":  list(tool_counts.keys()),
            "Count": list(tool_counts.values())
        }).sort_values("Count", ascending=True)

        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=df_tools["Tool"], x=df_tools["Count"], orientation='h',
            marker=dict(color='#60a5fa', line=dict(color='#3b82f6', width=0)),
            text=df_tools["Count"], textposition='auto',
            textfont=dict(color='#1e293b', size=12, family='DM Sans')
        ))
        fig.update_layout(
            paper_bgcolor='#1a1f2e', plot_bgcolor='#1a1f2e',
            font=dict(color='#94a3b8', family='DM Sans', size=11),
            margin=dict(t=10, b=10, l=10, r=10), height=200, showlegend=False,
            xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
            yaxis=dict(showgrid=False, tickfont=dict(color='#94a3b8', size=11))
        )
        # FIX: Changed use_container_width=True to width='stretch'
        st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})
    else:
        st.markdown('<p style="color:#64748b;padding:2rem 1rem;text-align:center;font-size:0.9rem;">No tool calls recorded yet.</p>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def _render_conversation_flow_chart(msgs):
    """Render conversation flow chart."""
    st.markdown("""
<div style="background:#1a1f2e; padding:1.5rem; border-radius:16px; border:1px solid #2d3548; margin-bottom:1.5rem; box-shadow:0 4px 12px rgba(0,0,0,0.15);">
  <h3 style="margin:0 0 1rem 0; font-family:'DM Sans',sans-serif; font-weight:600; font-size:0.95rem; color:#94a3b8;">📈 Conversation Flow</h3>
""", unsafe_allow_html=True)

    if len(msgs) > 1:
        df_msgs = pd.DataFrame({
            "Turn":   list(range(1, len(msgs) + 1)),
            "Role":   [m["role"].title() for m in msgs],
            "Length": [len(m["content"]) for m in msgs]
        })

        fig = go.Figure()
        for role, color in [("User", "#60a5fa"), ("Assistant", "#818cf8")]:
            role_data = df_msgs[df_msgs["Role"] == role]
            fig.add_trace(go.Bar(
                x=role_data["Turn"], y=role_data["Length"], name=role,
                marker=dict(color=color, line=dict(width=0)),
                hovertemplate=f'{role}<br>Turn: %{{x}}<br>Length: %{{y}}<extra></extra>'
            ))
        fig.update_layout(
            paper_bgcolor='#1a1f2e', plot_bgcolor='#1a1f2e',
            font=dict(color='#94a3b8', family='DM Sans', size=11),
            margin=dict(t=10, b=10, l=10, r=10), height=200, barmode='group', showlegend=False,
            xaxis=dict(showgrid=False, tickfont=dict(color='#94a3b8', size=10), zeroline=False),
            yaxis=dict(showgrid=False, showticklabels=False, zeroline=False)
        )
        # FIX: Changed use_container_width=True to width='stretch'
        st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})
    else:
        st.markdown('<p style="color:#64748b;padding:2rem 1rem;text-align:center;font-size:0.9rem;">Send messages to see conversation flow.</p>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def _render_cost_chart(cost_log, total_cost, total_tokens):
    """Render cost per interaction chart."""
    st.markdown("""
<div style="background:#1a1f2e; padding:1.5rem; border-radius:16px; border:1px solid #2d3548; margin-bottom:1.5rem; box-shadow:0 4px 12px rgba(0,0,0,0.15);">
  <h3 style="margin:0 0 1rem 0; font-family:'DM Sans',sans-serif; font-weight:600; font-size:0.95rem; color:#94a3b8;">💰 Cost Per Interaction</h3>
""", unsafe_allow_html=True)

    if cost_log:
        df_cost = pd.DataFrame({
            "Interaction": list(range(1, len(cost_log) + 1)),
            "Cost ($)":    [c.get("cost", 0) for c in cost_log]
        })

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_cost["Interaction"], y=df_cost["Cost ($)"], mode='lines+markers',
            line=dict(color='#60a5fa', width=2),
            marker=dict(size=6, color='#60a5fa', line=dict(color='#1a1f2e', width=2)),
            fill='tozeroy', fillcolor='rgba(96, 165, 250, 0.1)',
            hovertemplate='Interaction %{x}<br>Cost: $%{y:.6f}<extra></extra>'
        ))
        fig.update_layout(
            paper_bgcolor='#1a1f2e', plot_bgcolor='#1a1f2e',
            font=dict(color='#94a3b8', family='DM Sans'),
            margin=dict(t=10, b=40, l=10, r=10), height=180, showlegend=False,
            xaxis=dict(showgrid=True, gridcolor='#2d3548',
                       tickfont=dict(color='#64748b', size=10), zeroline=False),
            yaxis=dict(showgrid=False, showticklabels=False, zeroline=False)
        )
        # FIX: Changed use_container_width=True to width='stretch'
        st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})

        col_a, col_b = st.columns(2)
        avg_cost   = total_cost / max(len(cost_log), 1)
        avg_tokens = int(total_tokens / max(len(cost_log), 1))

        with col_a:
            st.markdown(f"""
<div style="margin-top:1rem;">
  <div style="font-size:0.75rem;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;font-weight:600;">Average Cost/Message</div>
  <div style="font-size:2rem;font-weight:700;color:#e2e8f0;font-family:'DM Sans',sans-serif;margin-top:0.3rem;">${avg_cost:.5f}</div>
</div>""", unsafe_allow_html=True)

        with col_b:
            st.markdown(f"""
<div style="margin-top:1rem;">
  <div style="font-size:0.75rem;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;font-weight:600;">Average Tokens/Message</div>
  <div style="font-size:2rem;font-weight:700;color:#e2e8f0;font-family:'DM Sans',sans-serif;margin-top:0.3rem;">{avg_tokens:,}</div>
</div>""", unsafe_allow_html=True)
    else:
        st.markdown('<p style="color:#64748b;padding:2rem 1rem;text-align:center;font-size:0.9rem;">Cost tracking begins after first message.</p>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def _render_query_log_table(query_log):
    """Render RAG query translations table."""
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
<div style="background:#1a1f2e; padding:1.5rem; border-radius:16px; border:1px solid #2d3548; margin-bottom:1.5rem; box-shadow:0 4px 12px rgba(0,0,0,0.15);">
  <h3 style="margin:0 0 1rem 0; font-family:'DM Sans',sans-serif; font-weight:600; font-size:0.95rem; color:#94a3b8;">🔍 RAG Query Translations</h3>
""", unsafe_allow_html=True)
    df_q = pd.DataFrame(query_log)
    # FIX: Changed use_container_width=True to width='stretch'
    st.dataframe(df_q, width='stretch')
    st.markdown('</div>', unsafe_allow_html=True)


def _render_export_buttons(msgs, tool_log, cost_log, query_log, 
                           total_msgs, total_tools, total_tokens, total_cost):
    """Render export buttons."""
    from utils.export_utils import export_to_pdf, PDF_EXPORT_AVAILABLE
    
    st.markdown("<br>", unsafe_allow_html=True)
    ec1, ec2, ec3 = st.columns(3)
    
    with ec1:
        export_data = {
            "session_timestamp": datetime.now().isoformat(),
            "messages":  msgs,
            "tool_log":  tool_log,
            "cost_log":  cost_log,
            "query_log": query_log,
            "summary": {
                "total_messages": total_msgs,
                "tool_calls":     total_tools,
                "total_tokens":   total_tokens,
                "total_cost_usd": round(total_cost, 6)
            }
        }
        st.download_button(
            "⬇️ Export JSON",
            data=json.dumps(export_data, indent=2, default=str),
            file_name=f"career_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    with ec2:
        if msgs:
            chat_text = "\n\n".join(
                f"[{m['role'].upper()}]\n{m['content']}"
                for m in msgs
            )
            st.download_button(
                "⬇️ Export TXT",
                data=chat_text,
                file_name=f"career_chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    with ec3:
        if PDF_EXPORT_AVAILABLE and msgs:
            try:
                pdf_buffer = export_to_pdf(msgs)
                st.download_button(
                    "⬇️ Export PDF",
                    data=pdf_buffer,
                    file_name=f"career_chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf"
                )
            except Exception as e:
                st.caption("PDF export unavailable")
        else:
            st.caption("PDF export: `pip install reportlab`")