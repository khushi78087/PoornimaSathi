function linkify(text) {
const urlPattern = /(\b(https?|ftp|file):\/\/[-A-Z0-9+&@#\/%?=~_|!:,.;]*[-A-Z0-9+&@#\/%=~_|])/ig;
return text.replace(urlPattern, '<a href="$1" target="_blank" style="color: #007bff; text-decoration: underline;">$1</a>');
}
class Chatbox {
    constructor() {
        this.args = {
            openButton: document.querySelector('.chatbox__button'),
            chatBox: document.querySelector('.chatbox__support'),
            sendButton: document.querySelector('.send__button')
        }


        this.state = false;
        this.messages = [];
    }

    display() {
        const { openButton, chatBox, sendButton } = this.args;

        openButton.addEventListener('click', () => this.toggleState(chatBox))
        sendButton.addEventListener('click', () => this.onSendButton(chatBox))

        const node = chatBox.querySelector('input');
        node.addEventListener("keyup", ({ key }) => {
            if (key === "Enter") {
                this.onSendButton(chatBox)
            }
        })
    }
    toggleState(chatbox) {
        this.state = !this.state;
        if (this.state) {
            chatbox.classList.add('chatbox--active')
        } else {
            chatbox.classList.remove('chatbox--active')
        }
    }
   onSendButton(chatbox) {
    var textField = chatbox.querySelector('input');
    let text1 = textField.value;
    
    if (text1 === "") {
        return;
    }

    // 1. Add User message to the list
    let msg1 = { name: "User", message: text1 };
    this.messages.push(msg1);
    
    // 2. Update the UI IMMEDIATELY so the user sees their text
    this.updateChatText(chatbox);
    textField.value = ''; // Clear the input box

    // 3. Send to Python
    fetch($SCRIPT_ROOT + '/predict', {
        method: 'POST',
        body: JSON.stringify({ message: text1 }),
        mode: 'cors',
        headers: {
            'Content-Type': 'application/json'
        },
        })
            .then(r => r.json())
            .then(r => {
                let msg2 = { name: "Sam", message: r.answer };
                this.messages.push(msg2);
                this.updateChatText(chatbox)
                textField.value = ''

            }).catch((error) => {
                console.error('Error:', error);
                this.updateChatText(chatbox)
                textField.value = ''
            });
    }

 updateChatText(chatbox) {
    var html = '';
    this.messages.slice().reverse().forEach(function (item, index) {
        let message = item.message;

        // 1. Handle Bold Text (**text**)
        message = message.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

        // 2. Handle Markdown Links [Text](URL) 
        // We use rel="noreferrer" to bypass 403 Forbidden errors
        const markdownLinkRegex = /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g;
        message = message.replace(markdownLinkRegex, function(match, text, url) {
            return `<a href="${url}" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer" style="color: #007bff; font-weight: bold; text-decoration: underline;">${text}</a>`;
        });

        // 3. Handle Bullet Points (only if message contains '*' at start of line)
        if (message.includes('* ')) {
            message = message.replace(/^\* (.*)/gm, '<li>$1</li>');
            message = '<ul style="margin: 5px 0; padding-left: 20px;">' + message + '</ul>';
        }

        // 4. Handle Line Breaks
        message = message.replace(/\n/g, '<br>');

        if (item.name === "Sam") {
            html += '<div class="messages__item messages__item--visitor">' + message + '</div>';
        } else {
            html += '<div class="messages__item messages__item--operator">' + message + '</div>';
        }
    });

    const chatmessage = chatbox.querySelector('.chatbox__messages');
    chatmessage.innerHTML = html; 
}
}

const chatbox = new Chatbox();
chatbox.display();