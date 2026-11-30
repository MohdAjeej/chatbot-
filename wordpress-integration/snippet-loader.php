<?php
/**
 * Dental Chatbot Widget Loader
 *
 * How to use:
 * 1. Upload chat-widget.js and chat-widget.css somewhere on your server
 *    (e.g. wp-content/uploads/chatbot/) OR host them yourself and update
 *    the URLs below.
 * 2. Add this code via:
 *    - The "Code Snippets" plugin (recommended, safest), OR
 *    - Your theme's functions.php (Appearance > Theme File Editor)
 * 3. Update BACKEND_URL below to your deployed backend's URL.
 */

function dental_chatbot_enqueue_assets() {
    $widget_base_url = 'https://yourclinic.com/wp-content/uploads/chatbot/';
    $backend_url = 'https://your-backend-service.com/api';

    wp_enqueue_style(
        'dental-chatbot-style',
        $widget_base_url . 'chat-widget.css',
        [],
        '1.0.0'
    );

    wp_enqueue_script(
        'dental-chatbot-widget',
        $widget_base_url . 'chat-widget.js',
        [],
        '1.0.0',
        true // load in footer
    );

    // Pass backend URL + label as data attributes on the script tag
    add_filter('script_loader_tag', function ($tag, $handle) use ($backend_url) {
        if ($handle === 'dental-chatbot-widget') {
            $tag = str_replace(
                ' src=',
                ' data-backend-url="' . esc_url($backend_url) . '" data-label="Chat with us" src=',
                $tag
            );
        }
        return $tag;
    }, 10, 2);
}
add_action('wp_enqueue_scripts', 'dental_chatbot_enqueue_assets');
