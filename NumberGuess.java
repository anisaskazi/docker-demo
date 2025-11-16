import java.util.*;

public class NumberGuess {
    private static final Scanner sc = new Scanner(System.in);
    private static final Random rand = new Random();

    private static class Mode {
        final String name; final int max; final int tries;
        Mode(String n, int m, int t){ name=n; max=m; tries=t; }
    }

    private static final Mode[] MODES = {
        new Mode("Easy",   50, 10),
        new Mode("Medium",100, 7),
        new Mode("Hard",  500, 9)
    };

    public static void main(String[] args){
        System.out.println("=== Guess The Number ===");
        int bestScore = Integer.MAX_VALUE;

        do {
            Mode mode = chooseMode();
            int secret = 1 + rand.nextInt(mode.max);
            System.out.println("\nI'm thinking of a number between 1 and " + mode.max +
                               ". You have " + mode.tries + " tries. Good luck!");

            int attempts = playRound(secret, mode);
            if (attempts > 0) {
                System.out.println("You won in " + attempts + " attempts!");
                if (attempts < bestScore) {
                    bestScore = attempts;
                    System.out.println("🏆 New personal best!");
                } else if (bestScore != Integer.MAX_VALUE) {
                    System.out.println("Best so far: " + bestScore + " attempts.");
                }
            } else {
                System.out.println("Out of tries! The number was: " + secret);
            }
        } while (askReplay());

        System.out.println("Thanks for playing! 👋");
    }

    private static Mode chooseMode(){
        while (true) {
            System.out.println("\nChoose difficulty:");
            for (int i=0;i<MODES.length;i++){
                System.out.printf("%d) %s  (1-%d, %d tries)%n",
                        i+1, MODES[i].name, MODES[i].max, MODES[i].tries);
            }
            System.out.print("Enter 1/2/3: ");
            String in = sc.nextLine().trim();
            if (in.matches("[1-3]")) return MODES[Integer.parseInt(in)-1];
            System.out.println("Invalid choice. Try again.");
        }
    }

    private static int playRound(int secret, Mode mode){
        int low = 1, high = mode.max;
        for (int attempt=1; attempt<=mode.tries; attempt++){
            int guess = readInt("Try " + attempt + "/" + mode.tries +
                                " — enter a number (" + low + "-" + high + "): ", low, high);

            if (guess == secret) return attempt;

            // Hints
            int diff = Math.abs(secret - guess);
            String heat = diff <= mode.max/50 ? "🔥 Ultra close!"
                        : diff <= mode.max/20 ? "🔥 Very hot!"
                        : diff <= mode.max/10 ? "🌡️ Warm"
                        : "❄️ Cold";

            if (guess < secret) {
                System.out.println("Higher! " + heat);
                low = Math.max(low, guess+1);
            } else {
                System.out.println("Lower! " + heat);
                high = Math.min(high, guess-1);
            }
        }
        return 0; // lost
    }

    private static int readInt(String prompt, int min, int max){
        while (true) {
            System.out.print(prompt);
            String s = sc.nextLine().trim();
            try {
                int val = Integer.parseInt(s);
                if (val < min || val > max) {
                    System.out.println("Please enter between " + min + " and " + max + ".");
                } else return val;
            } catch (NumberFormatException e){
                System.out.println("Not a number. Try again.");
            }
        }
    }

    private static boolean askReplay(){
        System.out.print("\nPlay again? (y/n): ");
        String s = sc.nextLine().trim().toLowerCase();
        return s.startsWith("y");
    }
}

