import React from 'react';
import LandingPage from './components/LandingPage';
import ChatWindow from './components/ChatWindow';

export default function App() {
  const [isChatOpen, setIsChatOpen] = React.useState(false);
  const [userProfile, setUserProfile] = React.useState({
    age: '', income: '', category: '', state: '', occupation: '', gender: ''
  });

  const handleProfileChange = (field, value) => {
    if (typeof field === 'object' && field !== null) {
      setUserProfile(field);
    } else {
      setUserProfile(prev => ({ ...prev, [field]: value }));
    }
  };

  const resetProfile = () => setUserProfile({
    age: '', income: '', category: '', state: '', occupation: '', gender: ''
  });

  return (
    <>
      <LandingPage onOpenChat={() => setIsChatOpen(true)} />
      {isChatOpen && (
        <ChatWindow
          userProfile={userProfile}
          onProfileChange={handleProfileChange}
          onResetProfile={resetProfile}
          onClose={() => setIsChatOpen(false)}
        />
      )}
    </>
  );
}