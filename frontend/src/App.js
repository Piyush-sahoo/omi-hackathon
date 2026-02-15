import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [conversations, setConversations] = useState([]);
  const [actions, setActions] = useState([]);
  const [userIntents, setUserIntents] = useState([]);
  const [daySummary, setDaySummary] = useState('');
  const [availableTools, setAvailableTools] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState(new Date());

  // Fetch data from backend
  const fetchData = async () => {
    try {
      // Fetch conversations
      const convResponse = await axios.get(`${API_URL}/api/conversations`);
      setConversations(convResponse.data.conversations || []);

      // Fetch user intents
      const intentsResponse = await axios.get(`${API_URL}/api/user-intents`);
      setUserIntents(intentsResponse.data.intents || []);

      // Fetch actions
      const actionsResponse = await axios.get(`${API_URL}/api/actions`);
      setActions(actionsResponse.data.actions || []);

      // Fetch day summary
      const summaryResponse = await axios.get(`${API_URL}/api/summary`);
      setDaySummary(summaryResponse.data.summary || 'No summary available');

      // Fetch available tools
      const toolsResponse = await axios.get(`${API_URL}/api/tools`);
      setAvailableTools(toolsResponse.data.tools || []);

      setLastUpdate(new Date());
      setLoading(false);
    } catch (error) {
      console.error('Error fetching data:', error);
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    // Refresh every 5 seconds
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="App">
      <header className="header">
        <h1>🎙️ Omi Executive Assistant</h1>
        <p className="subtitle">Real-time AI Assistant Dashboard</p>
        <div className="last-update">
          Last updated: {lastUpdate.toLocaleTimeString()}
        </div>
      </header>

      <div className="dashboard">
        {/* Section 1: Conversation History */}
        <div className="section conversation-section">
          <div className="section-header">
            <h2>💬 Conversation History</h2>
            <span className="badge">{conversations.length} conversations</span>
          </div>
          <div className="section-content">
            {loading ? (
              <div className="loading">Loading conversations...</div>
            ) : conversations.length === 0 ? (
              <div className="empty-state">
                <p>No conversations yet. Start talking to Omi!</p>
              </div>
            ) : (
              <div className="conversation-list">
                {conversations.map((conv, index) => (
                  <div key={index} className="conversation-item">
                    <div className="conversation-time">
                      {new Date(conv.timestamp).toLocaleString()}
                    </div>
                    <div className="conversation-text">
                      <strong>You:</strong> {conv.transcript}
                    </div>
                    {conv.summary && (
                      <div className="conversation-summary">
                        <em>Summary: {conv.summary}</em>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Section 1.5: Your Actions/Intents */}
        <div className="section intents-section">
          <div className="section-header">
            <h2>🎯 Your Actions</h2>
            <span className="badge">{userIntents.length} intents</span>
          </div>
          <div className="section-content">
            {loading ? (
              <div className="loading">Loading your actions...</div>
            ) : userIntents.length === 0 ? (
              <div className="empty-state">
                <p>No actions detected yet.</p>
              </div>
            ) : (
              <div className="intents-list">
                {userIntents.map((intent, index) => (
                  <div key={index} className="intent-item">
                    <div className="intent-header">
                      <span className="intent-icon">👤</span>
                      <span className="intent-action">{intent.intent}</span>
                      <span className="intent-time">
                        {new Date(intent.timestamp).toLocaleTimeString()}
                      </span>
                    </div>
                    <div className="intent-details">
                      {intent.details}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Section 2: Omi Actions */}
        <div className="section actions-section">
          <div className="section-header">
            <h2>⚡ Omi Actions</h2>
            <span className="badge">{actions.length} actions</span>
          </div>
          <div className="section-content">
            {loading ? (
              <div className="loading">Loading actions...</div>
            ) : actions.length === 0 ? (
              <div className="empty-state">
                <p>No actions taken yet. Omi will execute actions based on your requests.</p>
              </div>
            ) : (
              <div className="actions-list">
                {actions.map((action, index) => (
                  <div key={index} className={`action-item ${action.success ? 'success' : 'failed'}`}>
                    <div className="action-header">
                      <span className="action-icon">
                        {action.success ? '✅' : '❌'}
                      </span>
                      <span className="action-name">
                        {action.tool === 'trigger_vapi_call' && '📞 Phone Call'}
                        {action.tool === 'research_topic' && '🔍 Web Research'}
                        {action.tool === 'create_google_doc' && '📄 Google Doc Created'}
                        {action.tool === 'schedule_event' && '📅 Calendar Event'}
                        {action.tool === 'create_gmail_draft' && '✉️ Email Draft'}
                        {action.tool === 'store_conversation' && '💾 Stored Conversation'}
                        {action.tool === 'store_commitment' && '📋 Task Stored'}
                        {action.tool === 'get_day_summary' && '📊 Day Summary'}
                        {action.tool === 'get_pending_tasks' && '📝 Tasks Retrieved'}
                        {!['trigger_vapi_call', 'research_topic', 'create_google_doc', 'schedule_event', 'create_gmail_draft', 'store_conversation', 'store_commitment', 'get_day_summary', 'get_pending_tasks'].includes(action.tool) && action.tool}
                      </span>
                      <span className="action-time">
                        {new Date(action.timestamp).toLocaleTimeString()}
                      </span>
                    </div>
                    <div className="action-details">
                      {/* Show specific details based on action type */}
                      {action.tool === 'trigger_vapi_call' && action.arguments && (
                        <div className="action-summary">
                          <strong>Called:</strong> {action.arguments.person_name} ({action.arguments.phone_number})
                          <br />
                          <strong>Message:</strong> {action.arguments.message}
                        </div>
                      )}
                      
                      {action.tool === 'research_topic' && action.arguments && (
                        <div className="action-summary">
                          <strong>Topic:</strong> {action.arguments.topic}
                          <br />
                          <strong>Depth:</strong> {action.arguments.depth || 'quick'}
                          {action.result && action.result.summary && (
                            <>
                              <br />
                              <strong>Summary:</strong> {action.result.summary.substring(0, 200)}...
                            </>
                          )}
                        </div>
                      )}
                      
                      {action.tool === 'create_google_doc' && action.arguments && (
                        <div className="action-summary">
                          <strong>Title:</strong> {action.arguments.title}
                          <br />
                          <strong>Content:</strong> {action.arguments.content.substring(0, 150)}...
                          {action.result && action.result.doc_url && (
                            <>
                              <br />
                              <a href={action.result.doc_url} target="_blank" rel="noopener noreferrer" className="doc-link">
                                📄 Open Document
                              </a>
                            </>
                          )}
                        </div>
                      )}
                      
                      {action.tool === 'schedule_event' && action.arguments && (
                        <div className="action-summary">
                          <strong>Event:</strong> {action.arguments.title}
                          <br />
                          <strong>Time:</strong> {new Date(action.arguments.start_time).toLocaleString()}
                          <br />
                          <strong>Duration:</strong> {action.arguments.duration || 60} minutes
                          {action.arguments.attendees && action.arguments.attendees.length > 0 && (
                            <>
                              <br />
                              <strong>Attendees:</strong> {action.arguments.attendees.join(', ')}
                            </>
                          )}
                        </div>
                      )}
                      
                      {action.tool === 'create_gmail_draft' && action.arguments && (
                        <div className="action-summary">
                          <strong>To:</strong> {action.arguments.recipient}
                          <br />
                          <strong>Subject:</strong> {action.arguments.subject}
                          <br />
                          <strong>Body:</strong> {action.arguments.body.substring(0, 150)}...
                        </div>
                      )}
                      
                      {action.tool === 'store_commitment' && action.arguments && (
                        <div className="action-summary">
                          <strong>Task:</strong> {action.arguments.task}
                          <br />
                          <strong>Deadline:</strong> {action.arguments.deadline || 'Not specified'}
                          {action.arguments.related_person && (
                            <>
                              <br />
                              <strong>Related to:</strong> {action.arguments.related_person}
                            </>
                          )}
                        </div>
                      )}
                      
                      {action.tool === 'get_day_summary' && action.result && (
                        <div className="action-summary">
                          <strong>Summary:</strong> {action.result.summary ? action.result.summary.substring(0, 200) + '...' : 'No activities today'}
                        </div>
                      )}
                      
                      {/* Show raw data for debugging if needed */}
                      <details className="action-raw">
                        <summary>View Raw Data</summary>
                        <pre>{JSON.stringify({ arguments: action.arguments, result: action.result }, null, 2)}</pre>
                      </details>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Section 3: Other Information */}
        <div className="section info-section">
          <div className="section-header">
            <h2>📊 System Information</h2>
          </div>
          <div className="section-content">
            {/* Day Summary */}
            <div className="info-card">
              <h3>📅 Today's Summary</h3>
              <div className="info-content">
                {daySummary}
              </div>
            </div>

            {/* Available Tools */}
            <div className="info-card">
              <h3>🛠️ Available Tools</h3>
              <div className="tools-grid">
                {availableTools.map((tool, index) => (
                  <div key={index} className="tool-item">
                    <div className="tool-icon">{tool.icon}</div>
                    <div className="tool-name">{tool.name}</div>
                    <div className="tool-description">{tool.description}</div>
                  </div>
                ))}
              </div>
            </div>

            {/* System Status */}
            <div className="info-card">
              <h3>🔧 System Status</h3>
              <div className="status-grid">
                <div className="status-item">
                  <span className="status-label">Gmail:</span>
                  <span className="status-value">✅ Connected</span>
                </div>
                <div className="status-item">
                  <span className="status-label">Supabase:</span>
                  <span className="status-value">✅ Connected</span>
                </div>
                <div className="status-item">
                  <span className="status-label">Vapi:</span>
                  <span className="status-value">✅ Connected</span>
                </div>
                <div className="status-item">
                  <span className="status-label">Google Docs:</span>
                  <span className="status-value">✅ Connected</span>
                </div>
                <div className="status-item">
                  <span className="status-label">Calendar:</span>
                  <span className="status-value">✅ Connected</span>
                </div>
                <div className="status-item">
                  <span className="status-label">Research:</span>
                  <span className="status-value">✅ Connected</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
