<?php
/**
 * Optional: [dental_chatbot] shortcode.
 *
 * The widget in snippet-loader.php already loads site-wide as a floating
 * button, so this shortcode is only needed if you want to also embed a
 * visible "Chat with us" trigger inside specific page content (e.g. at the
 * bottom of a Services page).
 *
 * Usage in any WP page/post: [dental_chatbot]
 */

function dental_chatbot_shortcode() {
    return '<button onclick="document.getElementById(\'dc-toggle-btn\').click()" class="dental-chatbot-inline-btn">Chat with us about this treatment</button>';
}
add_shortcode('dental_chatbot', 'dental_chatbot_shortcode');
