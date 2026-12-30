// Answers in passing to whatever the player does: said without stopping, never longer than .8 seconds, else the other one is already gone. Hello, goodbye and "in a hurry" stand in present.js.
// No form for the person spoken to, so that one recording fits everybody. {a|b} = a man | a woman speaks. Recorded by tools/audio/speech/short.py, every voice has every kind. Format: docs/DIALOGUE.md.
export const LINES = {
  ps_yes: [
    ['psy_1', 'כן.', "Yes."],
    ['psy_2', 'כן, כן.', "Yes, yes."],
    ['psy_3', 'בטח.', "Sure."],
    ['psy_4', 'ברור!', "Of course!"],
  ],
  ps_no: [
    ['psn_1', 'לא.', "No."],
    ['psn_2', 'לא, לא.', "No, no."],
    ['psn_3', 'אין מצב.', "No way."],
    ['psn_4', 'מה פתאום!', "What an idea!"],
  ],
  ps_ok: [
    ['pso_1', 'סבבה.', "Cool."],
    ['pso_2', 'בסדר.', "All right."],
    ['pso_3', 'אין בעיה.', "No problem."],
    ['pso_4', 'יאללה.', "Let's go."],
  ],
  ps_sorry: [
    ['pss_1', 'סליחה!', "Sorry!"],
    ['pss_2', 'אוי, סליחה!', "Oh, sorry!"],
    ['pss_3', 'אופס!', "Oops!"],
    ['pss_4', 'סליחה, סליחה.', "Sorry, sorry."],
  ],
  ps_thanks: [
    ['pst_1', 'תודה!', "Thanks!"],
    ['pst_2', 'תודה רבה!', "Thanks a lot!"],
    ['pst_3', 'וואו, תודה!', "Wow, thanks!"],
    ['pst_4', 'תודה, תודה.', "Thank you, thank you."],
  ],
  ps_welcome: [
    ['psg_1', 'בכיף!', "My pleasure!"],
    ['psg_2', 'אין על מה.', "Don't mention it."],
    ['psg_3', 'בשמחה.', "Gladly."],
    ['psg_4', 'על לא דבר.', "You're welcome."],
  ],
  ps_wait: [
    ['psw_1', 'שנייה!', "One second!"],
    ['psw_2', 'רגע!', "Wait!"],
    ['psw_3', 'רגע, רגע.', "Wait, wait."],
    ['psw_4', 'עוד שנייה.', "Just a second."],
  ],
  ps_what: [
    ['psq_1', 'מה?', "What?"],
    ['psq_2', 'אה?', "Huh?"],
    ['psq_3', 'אני?', "Me?"],
    ['psq_4', 'סליחה?', "Pardon?"],
  ],
  ps_off: [
    ['psf_1', 'די!', "Stop it!"],
    ['psf_2', 'די כבר!', "Enough already!"],
    ['psf_3', 'נו, באמת.', "Oh, come on."],
    ['psf_4', 'לא רוצה!', "Not interested!"],
  ],
  ps_warn: [
    ['psr_1', 'זהירות!', "Careful!"],
    ['psr_2', 'היי, היי, היי!', "Hey, hey, hey!"],
    ['psr_3', 'אופה!', "Whoa!"],
    ['psr_4', 'לאט, לאט!', "Slow, slow!"],
  ],
};
